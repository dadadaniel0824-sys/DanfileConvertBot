import asyncio
import subprocess
import logging
from pathlib import Path
import fitz  # PyMuPDF
from pdf2docx import Converter

logger = logging.getLogger(__name__)

class ConversionError(Exception):
    pass

class ScannedPDFError(ConversionError):
    pass

class PasswordProtectedPDFError(ConversionError):
    pass

def _is_scanned_pdf(pdf_path: Path, sample_pages: int = 3) -> bool:
    """Check whether the first few pages contain almost no text."""
    doc = fitz.open(str(pdf_path))
    if doc.is_encrypted:
        doc.close()
        raise PasswordProtectedPDFError("PDF is encrypted.")
    total_text = ""
    for i, page in enumerate(doc):
        if i >= sample_pages:
            break
        total_text += page.get_text().strip()
    doc.close()
    return len(total_text) < 20

async def docx_to_pdf(input_path: Path, output_dir: Path) -> Path:
    """Use LibreOffice headless to convert DOCX to PDF."""
    cmd = [
        "libreoffice", "--headless", "--invisible",
        "--convert-to", "pdf:writer_pdf_Export",
        str(input_path), "--outdir", str(output_dir),
    ]
    try:
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await process.communicate()
        if process.returncode != 0:
            logger.error("LibreOffice stderr: %s", stderr.decode())
            raise ConversionError("LibreOffice conversion failed.")
    except FileNotFoundError:
        raise ConversionError("LibreOffice is not installed on the server.")

    output_pdf = output_dir / (input_path.stem + ".pdf")
    if not output_pdf.exists():
        raise ConversionError("PDF output file was not created.")
    return output_pdf

async def pdf_to_docx(input_path: Path, output_dir: Path) -> Path:
    """Use pdf2docx (runs in a thread to avoid blocking)."""
    if _is_scanned_pdf(input_path):
        raise ScannedPDFError("PDF contains no selectable text.")

    output_docx = output_dir / (input_path.stem + ".docx")

    def _convert():
        cv = Converter(str(input_path))
        cv.convert(str(output_docx))
        cv.close()

    try:
        await asyncio.to_thread(_convert)
    except Exception as exc:
        logger.exception("pdf2docx failed")
        raise ConversionError(f"PDF to Word failed: {exc}") from exc

    if not output_docx.exists():
        raise ConversionError("Word output file was not created.")
    return output_docx

async def pdf_to_txt(input_path: Path, output_dir: Path) -> Path:
    """Extract text using PyMuPDF (blocking, offload to thread)."""
    def _extract():
        doc = fitz.open(str(input_path))
        if doc.is_encrypted:
            doc.close()
            raise PasswordProtectedPDFError("PDF is encrypted.")
        text = "\n".join(page.get_text() for page in doc)
        doc.close()
        return text

    try:
        text = await asyncio.to_thread(_extract)
    except PasswordProtectedPDFError:
        raise
    except Exception as exc:
        raise ConversionError(f"PDF text extraction failed: {exc}") from exc

    if not text.strip():
        raise ScannedPDFError("No text found in PDF.")

    output_txt = output_dir / (input_path.stem + ".txt")
    output_txt.write_text(text, encoding="utf-8")
    return output_txt
