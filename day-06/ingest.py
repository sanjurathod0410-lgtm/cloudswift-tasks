import os
import fitz  # PyMuPDF
from langchain_text_splitters import RecursiveCharacterTextSplitter

PDF_DIR = "sample_pdfs"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100


def extract_pages(pdf_path: str) -> list[dict]:
    """Extracts text page-by-page from a PDF along with metadata."""
    doc = fitz.open(pdf_path)
    filename = os.path.basename(pdf_path)
    pages_data = []

    for page_idx in range(len(doc)):
        text = doc[page_idx].get_text("text").strip()
        if text:
            pages_data.append({
                "text": text,
                "metadata": {
                    "filename": filename,
                    "page_number": page_idx + 1,  # 1-indexed page number
                },
            })

    total_pages = len(doc)
    doc.close()
    return pages_data, total_pages


def chunk_documents(pages_data: list[dict]) -> list[dict]:
    """Splits extracted page text into overlapping chunks without breaking sentences."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks = []
    for page in pages_data:
        split_texts = splitter.split_text(page["text"])
        for chunk_text in split_texts:
            chunks.append({
                "content": chunk_text,
                "metadata": page["metadata"].copy(),
            })
    return chunks


def main():
    pdf_files = sorted(
        f for f in os.listdir(PDF_DIR) if f.lower().endswith(".pdf")
    )

    if not pdf_files:
        print(f"No PDF files found in '{PDF_DIR}/'.")
        return

    all_chunks = []
    file_stats = []

    for pdf_file in pdf_files:
        pdf_path = os.path.join(PDF_DIR, pdf_file)
        pages_data, total_pages = extract_pages(pdf_path)
        file_chunks = chunk_documents(pages_data)

        all_chunks.extend(file_chunks)
        file_stats.append({
            "filename": pdf_file,
            "total_pages": total_pages,
            "total_chunks": len(file_chunks),
        })

    # Calculate overall statistics
    total_pages_all = sum(s["total_pages"] for s in file_stats)
    total_chunks_all = len(all_chunks)
    avg_chunk_len = (
        sum(len(c["content"]) for c in all_chunks) / total_chunks_all
        if total_chunks_all > 0
        else 0
    )

    # Print clean statistics
    print("=" * 60)
    print("PDF INGESTION & CHUNKING SUMMARY")
    print("=" * 60)
    for stat in file_stats:
        print(
            f"File: {stat['filename']:<32} | "
            f"Pages: {stat['total_pages']} | "
            f"Chunks: {stat['total_chunks']}"
        )
    print("-" * 60)
    print(f"Total Pages Processed : {total_pages_all}")
    print(f"Total Chunks Created  : {total_chunks_all}")
    print(f"Average Chunk Length  : {avg_chunk_len:.1f} characters")
    print("=" * 60)

    # Print preview of 3 sample chunks with metadata
    print("\nSAMPLE CHUNKS PREVIEW (First 3):\n")
    for idx, chunk in enumerate(all_chunks[:3], start=1):
        print(f"--- Sample Chunk #{idx} ---")
        print(f"Metadata : {chunk['metadata']}")
        print(f"Length   : {len(chunk['content'])} chars")
        print(f"Content  :\n{chunk['content']}\n")


if __name__ == "__main__":
    main()
