# PDF Compressor

A lightweight desktop PDF compression tool built with Python, Tkinter, and PyMuPDF. It reduces PDF file sizes by optimizing embedded images and cleaning the PDF structure while keeping text and vector content in their native form.

**Languages:** English and Turkish  
**Platform:** Windows 10/11 (Python mode); the Python application can also run on other desktop platforms where Tkinter and PyMuPDF are available.

## Features

- English / Turkish interface language selector.
- Three compression profiles: Preserve Quality, Balanced, and Maximum Compression.
- Optimizes embedded raster images without rasterizing text or vector drawings.
- Keeps searchable text and vector sharpness wherever the source PDF stores them as text/vector objects.
- Supports password-protected PDFs when the correct password is supplied.
- Shows the original and output file sizes and the percentage saved.
- Never overwrites the source PDF.
- If the optimized output is larger than the source, copies the original unchanged instead.
- Processes the PDF locally; documents are not uploaded to a remote service.

## Compression profiles

| Profile | Target image DPI | JPEG quality | Intended use |
|---|---:|---:|---|
| Preserve Quality | 220 | 90 | Higher image quality, lighter compression |
| Balanced (Recommended) | 170 | 82 | Everyday use and a practical size/quality balance |
| Maximum Compression | 120 | 72 | Smaller files where more visible image degradation is acceptable |

These are image-processing targets, not guaranteed output sizes. Results depend on the PDF's existing images, resolution, compression, and structure. Vector-only or already optimized PDFs may not become smaller.

## Quick start on Windows

### Option A: Run from source

1. Install Python 3.10 or newer from [python.org](https://www.python.org/downloads/).
2. Download or clone this repository.
3. Open PowerShell in the repository folder and run:

```powershell
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
```

### Option B: Build a standalone Windows executable

Run these commands from PowerShell in the repository folder:

```powershell
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --windowed --name PDFCompressor --collect-all pymupdf app.py
```

The executable will be created at `dist/PDFCompressor.exe`. It does not require end users to install Python separately.

Alternatively, push a version tag such as `v1.0.0` to GitHub. The `Build Windows application` workflow builds the executable, generates a SHA-256 checksum, uploads both as a workflow artifact, and publishes them as assets on a GitHub Release for version tags.

### Publish a GitHub release

After committing the project to the repository, publish a version tag to trigger the Windows build and automatic GitHub Release:

```bash
git add .
git commit -m "Prepare PDF Compressor v1.0.0"
git push -u origin HEAD
git tag -a v1.0.0 -m "PDF Compressor 1.0.0"
git push origin v1.0.0
```

The workflow attaches `PDFCompressor.exe` and `PDFCompressor.exe.sha256` to the release. The executable is unsigned unless you sign it separately; the checksum only verifies file integrity and does not identify the publisher.

The generated executable is **not digitally signed automatically**. To sign it, obtain a valid code-signing certificate, install the Windows SDK (SignTool), set the environment variables below in PowerShell, and run the signing helper:

For a PFX certificate:

```powershell
$env:CODE_SIGNING_CERT_PATH = "C:\path\to\your-code-signing-certificate.pfx"
$env:CODE_SIGNING_CERT_PASSWORD = "your-certificate-password"
powershell -ExecutionPolicy Bypass -File .\scripts\sign_release.ps1
```

For a certificate installed in the Windows certificate store (for example, with a hardware token and its middleware):

```powershell
$env:CODE_SIGNING_CERT_SUBJECT = "Your verified publisher name"
powershell -ExecutionPolicy Bypass -File .\scripts\sign_release.ps1
```

Never commit a `.pfx` file, certificate password, or private key to GitHub. A valid signature identifies the publisher and detects post-signing changes; it does not guarantee that SmartScreen will suppress every first-download warning. See [Microsoft's SmartScreen guidance](https://learn.microsoft.com/windows/apps/package-and-deploy/smartscreen-reputation).

## Usage

1. Select the source PDF.
2. Choose where to save the compressed PDF.
3. Select a compression profile.
4. Click **Compress PDF**.
5. Review the before/after file sizes and the saved percentage.

For an encrypted PDF, the application asks for its password. The source file remains untouched.

## How it works

The application uses PyMuPDF's image-rewriting functionality to downsample and re-encode eligible embedded images. It then removes unused PDF objects and applies stream compression. It does not convert every page into a bitmap, so text and vector content are not deliberately flattened into images.

PDFs vary significantly. If a PDF contains mostly text, vector drawings, or images that are already efficiently compressed, the savings may be small. The application will not claim a size reduction when the optimized file is larger; it will save an unchanged copy of the original instead.

## Important limitations

- Re-saving a digitally signed PDF can invalidate its digital signature. Keep the original if signature validity matters.
- Maximum Compression can visibly reduce image quality, especially for small text embedded in scanned page images.
- The tool is a compressor, not an antivirus or PDF malware scanner.
- Always keep a backup of important documents.

## Development

Install development and build dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run tests:

```bash
python -m pytest -q
```

The GitHub Actions workflows run the test suite and build a Windows executable when a version tag (`v*`) is pushed.

## Dependencies and licensing

This project is distributed under **GNU Affero General Public License v3.0 only (AGPL-3.0-only)**. The complete license text is included in `LICENSE`; third-party licensing details are in `THIRD_PARTY_NOTICES.md`.

The PDF engine, [PyMuPDF](https://pymupdf.readthedocs.io/), is also available under AGPLv3 or a separate commercial license. The AGPL route is intended for compliant open-source distribution. Review the license obligations before redistributing binaries or incorporating this engine into proprietary software. For proprietary distribution, contact Artifex about a commercial PyMuPDF license.

## Disclaimer

This software is provided "as is", without warranty of any kind. Use it at your own risk and retain backups of important source documents.
