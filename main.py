import os
import pdfplumber
from pdf2image import convert_from_path
from paddleocr import PaddleOCR

INPUT_DIR = "INPUT_DIR"
OUTPUT_DIR = "OUTPUT_DIR"

os.makedirs(OUTPUT_DIR, exist_ok=True)

ocr = PaddleOCR(use_textline_orientation=True, lang="en")


def extract_text_from_pdf(pdf_path):
    text_pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, 1):
            text = page.extract_text()
            if text:
                text_pages.append({"Page": page_num, "Content": text})
    return text_pages


def extract_text_ocr(pdf_path):
    images = convert_from_path(pdf_path, dpi=300)
    text_pages = []

    for page_num, img in enumerate(images, 1):
        result = ocr.ocr(img, cls=True)
        page_lines = []
        for line in result:
            for _, (text, _) in line:
                page_lines.append(text)
        text_pages.append({"Page": page_num, "Content": "\n".join(page_lines)})

    return text_pages


def process_pdfs():
    for file in os.listdir(INPUT_DIR):
        if not file.lower().endswith(".pdf"):
            continue

        pdf_path = os.path.join(INPUT_DIR, file)
        output_file = os.path.join(OUTPUT_DIR, file.replace(".pdf", ".txt"))

        print(f"Processing {file}...")

        # step 1: Try to extract text directly
        text = extract_text_from_pdf(pdf_path)

        # step 2: If no text found, use OCR
        if not text:
            print("  ➜ Using OCR")
            text = extract_text_ocr(pdf_path)
        else:
            print("  ➜ Using direct text")

        with open(output_file, "w", encoding="utf-8") as f:
            # Format the text pages into readable output
            output_text = ""
            for page_data in text:
                output_text += (
                    f"\n--- Page {page_data['Page']} ---\n{page_data['Content']}\n"
                )
            f.write(output_text)

        print(f"  ➜ Saved to {output_file}")


if __name__ == "__main__":
    process_pdfs()
