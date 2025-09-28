from PyPDF2 import PdfReader, PdfWriter
import os

def extract_pages_and_text(input_pdf_path, output_pdf_path, text_output_path, page_numbers):
    """
    Extracts specific pages from a PDF and saves both the pages and extracted text.
    """
    # Initialize PDF reader and writer
    reader = PdfReader(input_pdf_path)
    writer = PdfWriter()
    extracted_text = ""

    # Loop through each requested page
    for page_num in page_numbers:
        if 0 <= page_num < len(reader.pages):
            page = reader.pages[page_num]
            writer.add_page(page)
            extracted_text += f"\n\n--- Page {page_num + 1} ---\n\n"
            extracted_text += page.extract_text() + "\n"
        else:
            print(f"Page {page_num + 1} does not exist (PDF has {len(reader.pages)} pages).")

    # Save the extracted pages to a new PDF file
    with open(output_pdf_path, "wb") as output_file:
        writer.write(output_file)
    print(f"Saved extracted pages to: {output_pdf_path}")

    # Save the extracted text to a .txt file
    with open(text_output_path, "w", encoding="utf-8") as text_file:
        text_file.write(extracted_text)
    print(f"Saved extracted text to: {text_output_path}")
    
    return text_output_path

if __name__ == "__main__":
    # Example usage - you'll modify these paths
    extract_pages_and_text(
        input_pdf_path= "books/grade 9-geography_fetena_net_e7de copy.pdf",  # Change this to your input PDF path!
        output_pdf_path= "books/sliced-output.pdf",  # Change this to your desired output path!
        text_output_path= "books/sliced-output.txt",  # Change this to your desired text output path!
        page_numbers=[i for i in range(5, 41)]  # Change this to your desired pages!
    )
