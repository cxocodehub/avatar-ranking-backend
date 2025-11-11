import PyPDF2
import re
from typing import List, Tuple

def extract_question_numbers_from_pdf():
    """Extract question numbers directly from the original PDF"""
    
    pdf_path = "pdfs/test2024.pdf"
    
    try:
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            
            print(f"PDF has {len(reader.pages)} pages")
            
            # Check specific pages for question numbers
            pages_to_check = [2, 13, 14]  # Page 3, 14, 15 (0-indexed: 2, 13, 14)
            
            for page_idx in pages_to_check:
                actual_page_num = page_idx + 1
                print(f"\n=== Page {actual_page_num} PDF Text Analysis ===")
                
                if page_idx < len(reader.pages):
                    page = reader.pages[page_idx]
                    text = page.extract_text()
                    
                    print(f"Extracted text length: {len(text)} characters")
                    
                    # Look for question number patterns
                    question_numbers = find_question_numbers_in_text(text)
                    
                    if question_numbers:
                        print(f"Found question numbers: {question_numbers}")
                    else:
                        print("No question numbers found")
                        
                    # Show first 300 characters for context
                    print(f"\nFirst 300 characters:")
                    print(text[:300])
                    
                else:
                    print(f"Page {actual_page_num} not found in PDF")
                    
    except Exception as e:
        print(f"Error reading PDF: {e}")

def find_question_numbers_in_text(text: str) -> List[int]:
    """Find question numbers in extracted text"""
    
    # Look for patterns like "1.", "23.", "31." etc.
    pattern = r'\b(\d+)\.\s'
    matches = re.findall(pattern, text)
    
    if matches:
        # Convert to integers and filter reasonable question numbers (1-50)
        question_nums = []
        for match in matches:
            num = int(match)
            if 1 <= num <= 50:  # Reasonable question number range
                question_nums.append(num)
        
        # Remove duplicates and sort
        return sorted(list(set(question_nums)))
    
    return []

if __name__ == "__main__":
    extract_question_numbers_from_pdf()