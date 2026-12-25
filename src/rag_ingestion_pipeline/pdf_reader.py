from rag_ingestion_pipeline.pdf_loader import extract_text_from_pdf
from src.core.config import PDF_PATH

pages = extract_text_from_pdf(PDF_PATH)

for page in pages:
    print(f"\n========== PAGE {page['page_number']} ==========")
    print(page["text"][:2000])


# if __name__ == "__main__":
#
#     pages = extract_text_from_pdf("data_pdfs/annual_report.pdf")
#
#     print("Total pages:", len(pages))
#
#     print("\nFirst page content:")
#     print(pages[0]["text"][:1000])