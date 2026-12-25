def create_chunks(pages, max_chunk_size=500):

    chunks = []

    for page in pages:

        page_number = page["page_number"]

        # Split extracted text into paragraphs
        paragraphs = page["text"].split("\n")

        for paragraph in paragraphs:

            paragraph = paragraph.strip()

            if not paragraph:
                continue

            # Skip empty or very short text
            if len(paragraph) < 2:
                continue

            # Keep paragraph as one chunk if within limit
            if len(paragraph) <= max_chunk_size:
                chunks.append({
                    "page_number": page_number,
                    "chunk_text": paragraph
                })

            else:
                # Split longer paragraphs into smaller chunks
                for start in range(0, len(paragraph), max_chunk_size):
                    chunk_text = paragraph[start:start + max_chunk_size]

                    chunks.append({
                        "page_number": page_number,
                        "chunk_text": chunk_text
                    })

    return chunks
# What was FY 2025 consolidated revenue
# What was Meridian's CEO's name?
# Precision Sensors revenue increased by