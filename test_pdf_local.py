import PyPDF2
import re
from typing import List, Dict
import os

def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text from PDF file"""
    with open(pdf_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
    return text

def split_by_questions(text: str) -> List[Dict]:
    """Split text by question numbers (1, 2, 3, etc.)"""
    # Pattern to match question numbers at start of line
    question_pattern = r'^\s*(\d+)\.?\s+'
    
    questions = []
    lines = text.split('\n')
    current_question = None
    current_content = []
    
    for line in lines:
        match = re.match(question_pattern, line)
        if match:
            # Save previous question
            if current_question is not None:
                questions.append({
                    'question_number': current_question,
                    'content': '\n'.join(current_content).strip()
                })
            
            # Start new question
            current_question = int(match.group(1))
            current_content = [line]
        else:
            if current_question is not None:
                current_content.append(line)
    
    # Save last question
    if current_question is not None:
        questions.append({
            'question_number': current_question,
            'content': '\n'.join(current_content).strip()
        })
    
    return questions

# Test with the PDF
pdf_path = "pdfs/test2024.pdf"
text = extract_text_from_pdf(pdf_path)

print("First 500 characters of extracted text:")
print(text[:500])
print("\n" + "="*50 + "\n")

questions = split_by_questions(text)
print(f"Questions found: {len(questions)}")

for i, q in enumerate(questions[:10]):  # Show first 10 questions
    print(f"\n{'='*60}")
    print(f"Question {q['question_number']}:")
    print(f"{'='*60}")
    print(q['content'])
    print(f"\nLength: {len(q['content'])} characters")
    if i >= 4:  # Show first 5 questions in detail
        break