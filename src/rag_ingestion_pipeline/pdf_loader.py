
import fitz
from src.core.config import PDF_PATH, UPLOAD_DIR

def extract_text_from_pdf(pdf_path):

    document = fitz.open(pdf_path)

    pages = []

    for page_number, page in enumerate(document):

        text = page.get_text("text")

        if text.strip():

            pages.append({
                "page_number": page_number + 1,
                "text": text
            })

    return pages


if __name__ == "__main__":

    pages = extract_text_from_pdf(PDF_PATH)

    print("Total pages:", len(pages))

    print("\nFirst page content:")
    print(pages[0]["text"][:1000])
