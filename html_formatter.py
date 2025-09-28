import re

def format_study_guide(input_text_path, output_html_path):
    """
    Reads a plain text study guide and converts it to a formatted HTML file.
    """
    # Read the raw text from the AI output file
    with open(input_text_path, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    # This list will hold all our HTML lines
    html_lines = []

    # Loop through each line of the original text and convert it to HTML
    for line in lines:
        line = line.strip()
        if not line:
            continue  # Skip empty lines

        # --- Define formatting rules ---

        # Main Title (Assume the first non-empty line is the title)
        if len(html_lines) == 0:
            html_lines.append(f'<h1>{line}</h1>')
            continue

        # Section Headers (Lines that are in ALL CAPS or have a certain pattern)
        if re.match(r'^[A-Z][A-Za-z\s]+:$', line) or re.match(r'^Section \d', line):
            # Remove the trailing colon if it exists
            line = line.rstrip(':')
            html_lines.append(f'<h2>{line}</h2>')
            continue

        # Sub-headers (Lines that are bolded in the original text)
        if line.startswith('**') and line.endswith('**'):
            stripped_line = line[2:-2]  # Remove the '**' from both ends
            html_lines.append(f'<h3>{stripped_line}</h3>')
            continue

        # Key Objectives / Important Lists
        if line.startswith('*   **'):
            # This is a bullet point with a bolded term
            # Extract the text and format it
            line_content = line[2:]  # Remove the initial '* '
            # Replace '**' with '<strong>' and '</strong>' tags
            formatted_line = line_content.replace('**', '<strong>', 1).replace('**', '</strong>', 1)
            html_lines.append(f'<ul><li>{formatted_line}</li></ul>')
            continue

        # Regular bullet points
        if line.startswith('*   '):
            html_lines.append(f'<ul><li>{line[4:]}</li></ul>')
            continue

        # Bold text for definitions (any text surrounded by **)
        if '**' in line:
            # Use a regex to replace all occurrences of **text** with <strong>text</strong>
            formatted_line = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', line)
            html_lines.append(f'<p>{formatted_line}</p>')
            continue

        # If none of the above, treat it as a regular paragraph
        html_lines.append(f'<p>{line}</p>')

    # Combine all the processed lines into a single string of HTML body content
    html_body_content = '\n'.join(html_lines)

    # Now, create a full HTML document with CSS styling
    full_html_template = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>AI Study Guide</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                line-height: 1.6;
                color: #333;
                max-width: 800px;
                margin: 0 auto;
                padding: 40px;
                background-color: #f8f9fa;
            }}
            h1 {{
                color: #2c3e50;
                text-align: center;
                border-bottom: 3px solid #3498db;
                padding-bottom: 15px;
            }}
            h2 {{
                color: #34495e;
                border-left: 4px solid #16a085;
                padding-left: 15px;
                margin-top: 2em;
            }}
            h3 {{
                color: #16a085;
            }}
            strong {{
                color: #e74c3c;
                text-decoration: underline;
            }}
            ul {{
                margin-left: 20px;
            }}
            li {{
                margin-bottom: 10px;
            }}
            p {{
                margin: 10px 0;
            }}
            .divider {{
                height: 1px;
                background-color: #ddd;
                margin: 2em 0;
            }}
        </style>
    </head>
    <body>
        {html_body_content}
    </body>
    </html>
    """

    # Save the beautiful HTML file
    with open(output_html_path, 'w', encoding='utf-8') as file:
        file.write(full_html_template)

    print(f"✅ Beautiful study guide saved to: {output_html_path}")
    print("Open this file in any web browser to view it!")

# Example usage - Run this function
if __name__ == "__main__":
    # Format the guide! Change the paths if needed.
    format_study_guide(
        input_text_path="output/ai_study_guide.txt", # Path to your AI's text output
        output_html_path="output/formatted_study_guide.html" # Where to save the HTML
    )