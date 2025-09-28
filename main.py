from pdf_extract import extract_pages_and_text
from AI_tutor import generate_study_notes

def main():
    # Step 1: Extract pages and text
    text_file = extract_pages_and_text(
        input_pdf_path="books/grade 9-geography_fetena_net_e7de copy.pdf",
        output_pdf_path="books/sliced_output.pdf",
        text_output_path="books/sliced_output.txt",
        page_numbers=[0, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18]
    )
    
    # Step 2: Generate study guide
    study_guide = generate_study_notes(text_file)
    print("Process completed successfully!")

if __name__ == "__main__":
    main()