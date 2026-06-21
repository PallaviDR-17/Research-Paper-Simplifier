import pdfplumber
import PyPDF2
import io


def extract_text_from_pdf(file_bytes: bytes) -> dict:
    """
    Extract text from PDF using pdfplumber with PyPDF2 fallback.
    Returns dict with full_text, pages list, and metadata.
    """
    result = {
        "full_text": "",
        "pages": [],
        "num_pages": 0,
        "metadata": {},
        "error": None,
    }

    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            result["num_pages"] = len(pdf.pages)
            all_text = []

            for i, page in enumerate(pdf.pages):
                page_text = page.extract_text() or ""
                result["pages"].append(
                    {"page_num": i + 1, "text": page_text, "char_count": len(page_text)}
                )
                all_text.append(page_text)

            result["full_text"] = "\n\n".join(all_text)

    except Exception as e:
        # Fallback to PyPDF2
        try:
            reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
            result["num_pages"] = len(reader.pages)
            all_text = []

            for i, page in enumerate(reader.pages):
                page_text = page.extract_text() or ""
                result["pages"].append(
                    {"page_num": i + 1, "text": page_text, "char_count": len(page_text)}
                )
                all_text.append(page_text)

            result["full_text"] = "\n\n".join(all_text)

            # Extract metadata
            if reader.metadata:
                result["metadata"] = {
                    "title": reader.metadata.get("/Title", ""),
                    "author": reader.metadata.get("/Author", ""),
                    "subject": reader.metadata.get("/Subject", ""),
                }

        except Exception as e2:
            result["error"] = f"Failed to extract PDF text: {str(e2)}"

    # Trim to avoid token overflow (~50k chars max for analysis)
    if len(result["full_text"]) > 50000:
        result["full_text"] = result["full_text"][:50000] + "\n\n[... content truncated for processing ...]"

    return result


def get_paper_preview(pages: list, num_pages: int = 3) -> str:
    """Return text from the first few pages for quick preview."""
    preview_pages = pages[:num_pages]
    return "\n\n".join([p["text"] for p in preview_pages])
