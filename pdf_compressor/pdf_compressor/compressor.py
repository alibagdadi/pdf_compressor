"""PDF image optimization and structural compression powered by PyMuPDF."""

from __future__ import annotations

import os
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path

try:
    import pymupdf
except ImportError:  # Keep the GUI importable so it can show a useful setup message.
    pymupdf = None  # type: ignore[assignment]


@dataclass(frozen=True)
class CompressionProfile:
    """Image optimization settings for one compression level."""

    dpi_target: int
    jpeg_quality: int


PROFILES: dict[str, CompressionProfile] = {
    "quality": CompressionProfile(dpi_target=220, jpeg_quality=90),
    "balanced": CompressionProfile(dpi_target=170, jpeg_quality=82),
    "maximum": CompressionProfile(dpi_target=120, jpeg_quality=72),
}


@dataclass(frozen=True)
class CompressionResult:
    source_size: int
    output_size: int
    saved_bytes: int
    saved_percent: float
    page_count: int
    original_kept: bool


class CompressionError(Exception):
    """Raised when a PDF cannot be compressed safely."""


class InvalidPasswordError(CompressionError):
    """Raised when an encrypted PDF password is missing or incorrect."""


def default_output_path(input_path: str | Path) -> Path:
    """Return a sibling output path without changing the source file."""

    source = Path(input_path)
    return source.with_name(f"{source.stem}_compressed.pdf")


def compress_pdf(
    input_path: str | Path,
    output_path: str | Path,
    profile_id: str = "balanced",
    password: str | None = None,
) -> CompressionResult:
    """Compress embedded images and optimize PDF structure.

    Text and vector objects remain vector-based. If optimization would make the
    result larger than the original, the exact original file is copied instead.
    The source PDF is never overwritten.
    """

    if pymupdf is None:
        raise CompressionError(
            "PyMuPDF is not installed. Install dependencies with: "
            "python -m pip install -r requirements.txt"
        )

    if profile_id not in PROFILES:
        raise CompressionError(f"Unknown compression profile: {profile_id}")

    source = Path(input_path).expanduser().resolve()
    destination = Path(output_path).expanduser().resolve()

    if not source.is_file():
        raise CompressionError("The selected source PDF does not exist.")
    if source.suffix.lower() != ".pdf":
        raise CompressionError("The source file must have a .pdf extension.")
    if destination.suffix.lower() != ".pdf":
        raise CompressionError("The output file must have a .pdf extension.")
    if source == destination:
        raise CompressionError("The output path must be different from the source path.")

    source_size = source.stat().st_size
    if source_size == 0:
        raise CompressionError("The selected PDF is empty.")

    destination.parent.mkdir(parents=True, exist_ok=True)
    profile = PROFILES[profile_id]
    temporary_path: Path | None = None

    try:
        # Create the temporary file in the destination folder so os.replace is
        # atomic on the same filesystem and an existing output remains intact
        # until a complete result is ready.
        file_descriptor, temporary_name = tempfile.mkstemp(
            prefix=f".{destination.stem}_",
            suffix=".tmp.pdf",
            dir=str(destination.parent),
        )
        os.close(file_descriptor)
        temporary_path = Path(temporary_name)

        with pymupdf.open(str(source)) as document:
            if document.needs_pass:
                if not password or document.authenticate(password) <= 0:
                    raise InvalidPasswordError(
                        "The PDF is password-protected. The password is missing or incorrect."
                    )

            page_count = document.page_count

            # Re-encode oversized embedded images. Text and vector drawings are
            # not rasterized, so their sharpness and searchability are retained.
            document.rewrite_images(
                dpi_threshold=profile.dpi_target + 1,
                dpi_target=profile.dpi_target,
                quality=profile.jpeg_quality,
                lossy=True,
                lossless=True,
                bitonal=True,
                color=True,
                gray=True,
                set_to_gray=False,
            )

            document.save(
                str(temporary_path),
                garbage=4,
                clean=True,
                deflate=True,
                deflate_images=True,
                deflate_fonts=True,
                use_objstms=1,
                compression_effort=100,
                encryption=pymupdf.PDF_ENCRYPT_KEEP,
            )

        optimized_size = temporary_path.stat().st_size
        original_kept = optimized_size >= source_size

        if original_kept:
            # Avoid presenting a larger file as a successful compression.
            shutil.copyfile(source, temporary_path)
            output_size = source_size
        else:
            output_size = optimized_size

        os.replace(temporary_path, destination)
        temporary_path = None

        saved_bytes = max(0, source_size - output_size)
        saved_percent = (saved_bytes / source_size * 100) if source_size else 0.0

        return CompressionResult(
            source_size=source_size,
            output_size=output_size,
            saved_bytes=saved_bytes,
            saved_percent=saved_percent,
            page_count=page_count,
            original_kept=original_kept,
        )

    except InvalidPasswordError:
        raise
    except CompressionError:
        raise
    except Exception as exc:
        raise CompressionError(f"PDF compression failed: {exc}") from exc
    finally:
        if temporary_path is not None:
            try:
                temporary_path.unlink(missing_ok=True)
            except OSError:
                pass
