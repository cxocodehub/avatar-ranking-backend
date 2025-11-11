import PyPDF2
import re
from typing import List

def analyze_page4_pdf():
    """Analyze page_4.pdf to find question numbers"""
    
    pdf_path = "question_images/page_4.pdf"
    
    try:
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            
            print(f"=== Page 4 PDF Analysis ===")
            print(f"PDF has {len(reader.pages)} page(s)")
            
            if len(reader.pages) > 0:
                page = reader.pages[0]  # First (and only) page
                text = page.extract_text()
                
                print(f"Extracted text length: {len(text)} characters")
                
                # Find question numbers
                question_numbers = find_question_numbers_in_text(text)
                
                print(f"\n=== Results ===")
                if question_numbers:
                    print(f"Number of questions: {len(question_numbers)}")
                    print(f"Question numbers: {question_numbers}")
                else:
                    print("No question numbers found")
                
                # Show extracted text for debugging
                print(f"\n=== Extracted Text (first 500 chars) ===")
                try:
                    print(text[:500])
                except UnicodeEncodeError:
                    print(text[:500].encode('ascii', 'ignore').decode('ascii'))
                
                # Look for all number patterns for debugging
                all_numbers = re.findall(r'\b(\d+)\b', text)
                print(f"\n=== All numbers found ===")
                print(f"All numbers in text: {all_numbers}")
                
            else:
                print("No pages found in PDF")
                
    except Exception as e:
        print(f"Error reading PDF: {e}")

def find_question_numbers_in_text(text: str) -> List[int]:
    """Find question numbers in extracted text - pattern: number+dot at start of line"""
    
    # Try multiple patterns to handle different PDF formatting
    patterns = [
        r'(?:^|\n)(\d+)\.',     # number+dot on same line
        r'(?:^|\n)(\d+)\s*\n\s*\.',  # number, then dot on next line
        r'(?:^|\n)(\d+)\n\.',   # number, newline, dot
    ]
    
    question_nums = set()
    
    for pattern in patterns:
        matches = re.findall(pattern, text, re.MULTILINE | re.DOTALL)
        for match in matches:
            num = int(match)
            # Filter reasonable question numbers (1-50)
            if 1 <= num <= 50:
                question_nums.add(num)
    
    return sorted(list(question_nums))

if __name__ == "__main__":
    analyze_page4_pdf()