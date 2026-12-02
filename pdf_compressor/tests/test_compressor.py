from __future__ import annotations

import pymupdf
import pytest

from pdf_compressor.compressor import (
    CompressionError,
    InvalidPasswordError,
    compress_pdf,
    default_output_path,
)


def create_text_pdf(path, *, user_password: str | None = None) -> None:
    document = pymupdf.open()
    page = document.new_page(width=595, height=842)
    page.insert_text((72, 90), "PDF Compressor automated test", fontsize=18)
    page.insert_text((72, 125), "Searchable text must remain searchable.", fontsize=11)

    save_options = {"garbage": 4, "deflate": True}
    if user_password:
        save_options.update(
            {
                "encryption": pymupdf.PDF_ENCRYPT_AES_256,
                "user_pw": user_password,
                "owner_pw": "test-owner-password",
            }
        )

    document.save(str(path), **save_options)
    document.close()


def test_default_output_path_uses_english_suffix(tmp_path):
    source = tmp_path / "sample.pdf"
    assert default_output_path(source) == tmp_path / "sample_compressed.pdf"


def test_compression_creates_readable_pdf_and_keeps_source(tmp_path):
    source = tmp_path / "source.pdf"
    output = tmp_path / "result.pdf"
    create_text_pdf(source)
    original_bytes = source.read_bytes()

    result = compress_pdf(source, output, profile_id="balanced")

    assert output.is_file()
    assert source.read_bytes() == original_bytes
    assert result.output_size <= result.source_size
    assert result.page_count == 1

    with pymupdf.open(str(output)) as compressed:
        assert compressed.page_count == 1
        assert "PDF Compressor automated test" in compressed[0].get_text()


def test_password_protected_pdf_preserves_encryption(tmp_path):
    source = tmp_path / "protected.pdf"
    output = tmp_path / "protected_compressed.pdf"
    create_text_pdf(source, user_password="correct-password")

    with pytest.raises(InvalidPasswordError):
        compress_pdf(source, output, profile_id="balanced", password="wrong-password")

    result = compress_pdf(source, output, profile_id="balanced", password="correct-password")
    assert result.page_count == 1

    with pymupdf.open(str(output)) as protected_output:
        assert protected_output.needs_pass
        assert protected_output.authenticate("correct-password") > 0
        assert "PDF Compressor automated test" in protected_output[0].get_text()


def test_missing_source_raises_clear_error(tmp_path):
    with pytest.raises(CompressionError, match="does not exist"):
        compress_pdf(tmp_path / "missing.pdf", tmp_path / "output.pdf")
