import fitz
import os
import re

def verify_question_content(pdf_path):
    """Verify if a question PDF contains readable content"""
    try:
        doc = fitz.open(pdf_path)
        page = doc.load_page(0)
        text = page.get_text()
        doc.close()
        
        # Check if it contains question-like content
        has_question_number = bool(re.search(r'\d+\.', text))
        has_options = bool(re.search(r'\([A-D]\)', text))
        word_count = len(text.split())
        
        return {
            'readable': len(text.strip()) > 10,
            'has_question_number': has_question_number,
            'has_options': has_options,
            'word_count': word_count,
            'text_preview': text[:200].replace('\n', ' ').strip().encode('ascii', 'ignore').decode('ascii')
        }
    except Exception as e:
        return {'error': str(e)}

def verify_all_questions():
    """Verify all extracted question PDFs"""
    question_files = []
    
    # Find all question PDF files
    for file in os.listdir('question_images'):
        if file.startswith('page_') and file.endswith('.pdf') and '_q_' in file:
            question_files.append(file)
    
    question_files.sort()
    
    print(f"Found {len(question_files)} question files to verify\n")
    
    # Group by question number
    questions_by_number = {}
    
    for file in question_files:
        # Extract question number from filename like "page_2_q_1.pdf"
        match = re.search(r'_q_(\d+)\.pdf', file)
        if match:
            q_num = int(match.group(1))
            if q_num not in questions_by_number:
                questions_by_number[q_num] = []
            questions_by_number[q_num].append(file)
    
    # Verify each question
    good_questions = 0
    issues = []
    
    for q_num in sorted(questions_by_number.keys()):
        files = questions_by_number[q_num]
        print(f"Question {q_num}: {len(files)} files")
        
        for file in files:
            file_path = f"question_images/{file}"
            verification = verify_question_content(file_path)
            
            if 'error' in verification:
                issues.append(f"  ERROR in {file}: {verification['error']}")
            elif not verification['readable']:
                issues.append(f"  ISSUE in {file}: Not readable")
            elif verification['word_count'] < 5:
                issues.append(f"  ISSUE in {file}: Too short ({verification['word_count']} words)")
            else:
                good_questions += 1
                print(f"  OK {file}: {verification['word_count']} words")
                if verification['text_preview']:
                    try:
                        print(f"    Preview: {verification['text_preview']}")
                    except UnicodeEncodeError:
                        print(f"    Preview: [Contains special characters - {len(verification['text_preview'])} chars]")
    
    print(f"\n=== VERIFICATION SUMMARY ===")
    print(f"Total files: {len(question_files)}")
    print(f"Good questions: {good_questions}")
    print(f"Issues found: {len(issues)}")
    
    if issues:
        print("\nISSUES:")
        for issue in issues:
            print(issue)
    
    # Show unique question numbers
    unique_questions = len(questions_by_number)
    print(f"\nUnique question numbers: {unique_questions}")
    print(f"Question range: {min(questions_by_number.keys())} to {max(questions_by_number.keys())}")

if __name__ == "__main__":
    verify_all_questions()