
import fitz
from docx import Document


def extract_text_from_pdf(file_path):
    """Extract text from a PDF document."""

    text = ""

    pdf_document = fitz.open(file_path)

    try:
        for page_number, page in enumerate(pdf_document, start=1):
            page_text = page.get_text()

            if page_text.strip():
                text += f"\n[Page {page_number}]\n"
                text += page_text

    finally:
        pdf_document.close()

    return text


def extract_text_from_docx(file_path):
    """Extract text from a DOCX document."""

    document = Document(file_path)

    paragraphs = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            paragraphs.append(paragraph.text)

    # Also extract text from tables
    for table in document.tables:
        for row in table.rows:
            row_text = " | ".join(
                cell.text.strip() for cell in row.cells
            )

            if row_text.strip():
                paragraphs.append(row_text)

    return "\n".join(paragraphs)


def extract_document_text(file_path, file_extension):

    file_extension = file_extension.lower().replace(".", "")

    if file_extension == "pdf":
        return extract_text_from_pdf(file_path)

    elif file_extension == "docx":
        return extract_text_from_docx(file_path)

    else:
        raise ValueError(
            "Unsupported document format. Upload PDF or DOCX."
        )


def split_text_into_chunks(text, chunk_size=1000, overlap=150):
    """
    Divide extracted text into overlapping chunks.

    Overlap helps preserve context between consecutive chunks.
    """

    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid chunk size or overlap.")

    words = text.split()

    chunks = []

    start = 0

    while start < len(words):

        end = start + chunk_size

        chunk = " ".join(words[start:end])

        if chunk.strip():
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks
