import os
import argparse
from pdfminer.high_level import extract_text

def extract_from_pdf(pdf_path):
    """
    Extracts text from a single PDF file.
    """
    try:
        print(f"Extracting text from: {pdf_path}")
        text = extract_text(pdf_path)
        return text
    except Exception as e:
        print(f"Error extracting {pdf_path}: {e}")
        return None

def main():
    parser = argparse.ArgumentParser(description="Extract text from PDF resumes")
    parser.add_argument("path", help="Path to a PDF file or directory containing PDFs")
    parser.add_argument("--output", help="Output directory for text files (optional)", default=None)
    
    args = parser.parse_args()
    
    targets = []
    if os.path.isdir(args.path):
        for root, _, files in os.walk(args.path):
            for file in files:
                if file.lower().endswith(".pdf"):
                    targets.append(os.path.join(root, file))
    elif os.path.isfile(args.path) and args.path.lower().endswith(".pdf"):
        targets.append(args.path)
    else:
        print("Invalid path or no PDF files found.")
        return

    if not targets:
        print("No PDF files found to process.")
        return

    for pdf_file in targets:
        text = extract_from_pdf(pdf_file)
        if text:
            if args.output:
                os.makedirs(args.output, exist_ok=True)
                base_name = os.path.basename(pdf_file)
                txt_name = os.path.splitext(base_name)[0] + ".txt"
                out_path = os.path.join(args.output, txt_name)
                try:
                    with open(out_path, "w", encoding="utf-8") as f:
                        f.write(text)
                    print(f"Saved text to: {out_path}")
                except Exception as e:
                    print(f"Error writing to file {out_path}: {e}")
            else:
                print("--- Extracted Text Start ---")
                print(text)
                print("--- Extracted Text End ---")
                print("\n")

if __name__ == "__main__":
    main()
