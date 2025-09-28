import google.generativeai as genai
import os
import json
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def initialize_ai():
    """Initialize the Gemini AI with API key"""
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        raise ValueError("Please set GEMINI_API_KEY in your .env file")
    
    genai.configure(api_key=api_key)
    return genai.GenerativeModel('gemini-2.5-flash')

def generate_glossary(textbook_content, output_file_path="output/glossary.json"):
    """
    Ask the AI to extract key terms and their definitions to build a glossary.
    """
    glossary_prompt = f"""
    Act as an expert academic content analyzer.
    To make it engaging, use the charismatic and elaborate style of Raymond Reddington from The Blacklist for explanations and analogies, but do not add any factual content from the show itself.
    Based EXCLUSIVELY on the following textbook content, extract the key terms, concepts, names, and vocabulary that are crucial for understanding the material.

    Textbook Content:
    {textbook_content}

    Instructions:
    1. Identify all important terms (e.g., "Hydrosphere", "Relative Location", "Vicinal Location").
    2. For each term, provide a concise definition based ONLY on the provided text.
    3. Format your response as a JSON array of objects. Each object must have two keys: "term" and "definition".
    4. Do not add any other text outside the JSON structure.
    5, for each question, format it in the JSON array with "question" and "answer" keys.

    Example format:
    [
        {{"term": "Hydrosphere", "definition": "All bodies of water on Earth's surface."}},
        {{"term": "Lithosphere", "definition": "The solid rocky layer covering Earth's surface."}}
        {{"question": "What is the Hydrosphere?", "answer": "All bodies of water on Earth's surface."}}
    ]
    """

    model = initialize_ai()
    print("Generating glossary...")
    response = model.generate_content(glossary_prompt)

    # Clean up markdown code block formatting if present
    glossary_text = response.text.strip()
    if glossary_text.startswith('```'):
        # Remove triple backticks and optional language label
        glossary_text = glossary_text.split('\n', 1)[-1] if '\n' in glossary_text else glossary_text
        glossary_text = glossary_text.strip('`')
        # Remove trailing triple backticks if present
        if glossary_text.endswith('```'):
            glossary_text = glossary_text[:-3].strip()

    try:
        # Try to parse the AI's response as JSON
        glossary_data = json.loads(glossary_text)

        # Save the glossary to a file
        os.makedirs(os.path.dirname(output_file_path), exist_ok=True)
        with open(output_file_path, 'w', encoding='utf-8') as f:
            json.dump(glossary_data, f, indent=2, ensure_ascii=False)

        print(f"Glossary saved to: {output_file_path}")
        return glossary_data

    except json.JSONDecodeError:
        print("Error: AI response was not valid JSON. Saving raw response for debugging.")
        with open("output/glossary_raw_error.txt", 'w', encoding='utf-8') as f:
            f.write(response.text)
        return []

def generate_study_notes(text_file_path, output_file_path="output/ai_study_guide.txt"):
    """
    Generates study notes from extracted text using Gemini AI
    """
    # Read the extracted text
    with open(text_file_path, 'r', encoding='utf-8') as file:
        textbook_content = file.read()

    # First, generate the glossary
    glossary = generate_glossary(textbook_content)
    
    # Create the prompt for the study guide
    prompt = f"""
    Act as an expert tutor for a 9th grade student. To make the guide engaging, use the charismatic and elaborate style of Raymond Reddington from The Blacklist for explanations and analogies, but do not add any factual content from the show itself.

    Based EXCLUSIVELY on the following textbook content, create a concise and well-organized study guide.

    Textbook Content:
    {textbook_content}

    Instructions for the study guide:
    1. Identify and list the key learning objectives.
    2. Summarize core concepts in easy-to-understand bullet points.
    3. Define important terms, vocabulary, and names. Enclose each key term in **double asterisks** so they are bolded.
    4. Do not add any information not present in the provided content.
    5. For EXAM QUESTIONS(make more than 20): For each major section and subsection, create a dedicated subsection titled "#### Exam Questions for [Section Title]" or "#### Exam Questions for [Subsection Title]" immediately after the content for that section. Place the relevant exam questions and answers there, grouped by section. Do NOT put all questions at the end. Each section should have at least 5 questions for simpler sections and more for important or difficult sections. Make sure the questions challenge the student, require recall of unique names, and touch every part of the section.
    6. Underline what might be asked in the exam by using **bold** for key points.
    7. Do not skip any sections. Recheck the content against the provided text.
    8. Use clear section headings. Start each major section with "### [Section Title]" and subsections with "#### [Subsection Title]". This is crucial for formatting. Make the structure beautiful and easy to study, with clear separation between content and questions.
    """

    # Initialize AI and generate content
    model = initialize_ai()
    print("Generating study guide...")
    response = model.generate_content(prompt)
    
    # Save the response
    os.makedirs(os.path.dirname(output_file_path), exist_ok=True)
    with open(output_file_path, "w", encoding='utf-8') as output_file:
        output_file.write(response.text)
    
    print(f"Study guide saved to: {output_file_path}")
    return response.text

if __name__ == "__main__":
    # Example usage
    study_guide = generate_study_notes("output/extracted_text.txt")
    print("\n----- STUDY GUIDE & GLOSSARY GENERATED -----\n")
