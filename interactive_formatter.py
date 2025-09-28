import re
import json

def create_interactive_study_guide(text_file_path, glossary_file_path, output_file_path="output/interactive_guide.html"):
    """
    Creates an interactive HTML study guide with clickable glossary terms
    """
    # Read the study guide text
    with open(text_file_path, 'r', encoding='utf-8') as f:
        study_guide = f.read()
    
    # Read the glossary
    with open(glossary_file_path, 'r', encoding='utf-8') as f:
        glossary = json.load(f)
    
    # Create a dictionary for quick term lookup
    glossary_dict = {item['term']: item['definition'] for item in glossary}
    
    # Convert markdown-style formatting to HTML
    html_content = study_guide

    # Convert headings
    html_content = re.sub(r'### (.*)', r'<h2>\1</h2>', html_content)
    html_content = re.sub(r'#### (.*)', r'<h3>\1</h3>', html_content)

    # Convert bullet points
    html_content = re.sub(r'^\* (.*)$', r'<li>\1</li>', html_content, flags=re.MULTILINE)
    html_content = re.sub(r'(<li>.*</li>)', r'<ul>\1</ul>', html_content, flags=re.DOTALL)

    # Make bold terms clickable (replace **term** with interactive element)
    for term in sorted(glossary_dict.keys(), key=len, reverse=True):
        if len(term) > 3:  # Only process terms longer than 3 characters
            pattern = r'\*\*' + re.escape(term) + r'\*\*'
            replacement = f'<span class="glossary-term" data-term="{term}" data-definition="{glossary_dict.get(term, "Definition not found")}">**{term}**</span>'
            html_content = re.sub(pattern, replacement, html_content)

    # Convert remaining bold text (that's not in the glossary)
    html_content = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', html_content)

    # Find and wrap questions in <ol> and make them clickable <a> links for answers
    def questions_to_ol(text):
        # Find blocks of consecutive numbered questions (e.g., 1. ...? 2. ...? 3. ...?)
        def ol_replacer(match):
            block = match.group(0)
            # Replace each question with <li><a ...>...</a></li>
            def li_replacer(qmatch):
                question = qmatch.group(2).strip()
                answer = "Answer not found."
                pattern = re.escape(qmatch.group(0)) + r'\n(.*)'
                answer_search = re.search(pattern, study_guide)
                if answer_search:
                    answer = answer_search.group(1).strip()
                # Use <a> for accessibility and link behavior
                return f'<li><a href="#" class="question-link" data-answer="{answer}"><strong>{question}</strong></a></li>'
            # Replace all numbered questions in the block
            block = re.sub(r'(\d+\. )(.*?\?)', li_replacer, block)
            return f'<ol>{block}</ol>'
        # Replace blocks of 2 or more consecutive numbered questions
        return re.sub(r'((?:\d+\. .*?\?\n?){2,})', ol_replacer, text)

    html_content = questions_to_ol(html_content)

    # For any remaining single questions (Q: or numbered), wrap as <ol><li>...</li></ol> with <a>
    def single_question_replacer(match):
        question = match.group(1).strip()
        answer = "Answer not found."
        pattern = re.escape(match.group(0)) + r'\n(.*)'
        answer_search = re.search(pattern, study_guide)
        if answer_search:
            answer = answer_search.group(1).strip()
        return f'<ol><li><a href="#" class="question-link" data-answer="{answer}"><strong>{question}</strong></a></li></ol>'

    html_content = re.sub(r'(Q[0-9]*:.*?\?)', single_question_replacer, html_content)

    # Add JS for question-link click to show answer in modal
    # (The rest of the script in the HTML template already handles .question-link if present)
    
        # Create the full HTML document
    html_template = '''
    <!DOCTYPE html>
    <html lang=\"en\">
    <head>
        <meta charset=\"UTF-8\">
        <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">
        <title>Interactive Study Guide</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                line-height: 1.6;
                color: #333;
                max-width: 900px;
                margin: 0 auto;
                padding: 20px;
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
            
            .glossary-term {{
                color: #e74c3c;
                text-decoration: underline;
                cursor: pointer;
                font-weight: bold;
            }}
            
            .glossary-term:hover {{
                background-color: #fdeaea;
            }}
            
            #definition-modal {{
                display: none;
                position: fixed;
                top: 50%;
                left: 50%;
                transform: translate(-50%, -50%);
                background: white;
                padding: 20px;
                border-radius: 8px;
                box-shadow: 0 4px 20px rgba(0,0,0,0.15);
                z-index: 1000;
                max-width: 500px;
                width: 80%;
                border: 2px solid #3498db;
            }}
            
            #modal-backdrop {{
                display: none;
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: rgba(0,0,0,0.5);
                z-index: 999;
            }}
            
            #modal-term {{
                font-size: 1.5em;
                color: #2c3e50;
                margin-bottom: 10px;
            }}
            
            #modal-definition {{
                font-size: 1.1em;
                line-height: 1.4;
            }}
            
            #close-modal {{
                position: absolute;
                top: 10px;
                right: 15px;
                font-size: 1.5em;
                cursor: pointer;
                color: #7f8c8d;
            }}
            
            #close-modal:hover {{
                color: #e74c3c;
            }}
            
            .search-box {{
                margin: 20px 0;
                padding: 10px;
                width: 100%;
                border: 1px solid #bdc3c7;
                border-radius: 4px;
            }}
        </style>
    </head>
    <body>
        <h1>Interactive Study Guide</h1>
        <input type=\"text\" id=\"term-search\" class=\"search-box\" placeholder=\"Search for terms...\">
    <div id="guide-content">{html_content}</div>
        <div id=\"modal-backdrop\"></div>
        <div id=\"definition-modal\">
            <span id=\"close-modal\">&times;</span>
            <h2 id=\"modal-term\"></h2>
            <p id=\"modal-definition\"></p>
        </div>
        <script>
            // Get DOM elements
            const modal = document.getElementById('definition-modal');
            const backdrop = document.getElementById('modal-backdrop');
            const modalTerm = document.getElementById('modal-term');
            const modalDefinition = document.getElementById('modal-definition');
            const closeBtn = document.getElementById('close-modal');
            const searchBox = document.getElementById('term-search');

            // Add click event to all glossary terms
            document.querySelectorAll('.glossary-term').forEach(function(term) {{
                term.addEventListener('click', function() {{
                    const termText = term.getAttribute('data-term');
                    const definition = term.getAttribute('data-definition');
                    modalTerm.textContent = termText;
                    modalDefinition.textContent = definition;
                    modal.style.display = 'block';
                    backdrop.style.display = 'block';
                }});
            }});

            // Add click event to all question links
            document.querySelectorAll('.question-link').forEach(function(link) {{
                link.addEventListener('click', function(e) {{
                    e.preventDefault();
                    const questionText = link.textContent;
                    const answer = link.getAttribute('data-answer');
                    modalTerm.textContent = questionText;
                    modalDefinition.textContent = answer;
                    modal.style.display = 'block';
                    backdrop.style.display = 'block';
                }});
            }});

            // Close modal when clicking close button or backdrop
            closeBtn.addEventListener('click', closeModal);
            backdrop.addEventListener('click', closeModal);

            function closeModal() {{
                modal.style.display = 'none';
                backdrop.style.display = 'none';
            }}

            // Add search functionality
            searchBox.addEventListener('input', function(e) {{
                const searchTerm = e.target.value.toLowerCase();
                document.querySelectorAll('.glossary-term').forEach(function(term) {{
                    const termText = term.getAttribute('data-term').toLowerCase();
                    if (termText.includes(searchTerm)) {{
                        term.style.backgroundColor = '#fdeaea';
                    }} else {{
                        term.style.backgroundColor = '';
                    }}
                }});
            }});

            // Close modal with Escape key
            document.addEventListener('keydown', function(e) {{
                if (e.key === 'Escape') closeModal();
            }});
        </script>
    </body>
    </html>
    '''.format(html_content=html_content)

    # Save the interactive HTML file
    with open(output_file_path, 'w', encoding='utf-8') as f:
        f.write(html_template)
    
    print(f"Interactive study guide saved to: {output_file_path}")

if __name__ == "__main__":
    create_interactive_study_guide(
        "output/ai_study_guide.txt", 
        "output/glossary.json",
        "output/interactive_guide.html"
    )