import PyPDF2
import re
from PIL import Image
import fitz
from typing import List

def get_question_numbers_from_pdf(pdf_path: str) -> List[int]:
    """Extract question numbers from PDF text"""
    
    with open(pdf_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        page = reader.pages[0]
        text = page.extract_text()
        
        # Pattern to find number+dot at start of line
        patterns = [
            r'(?:^|\n)(\d+)\.',
            r'(?:^|\n)(\d+)\s*\n\s*\.',
            r'(?:^|\n)(\d+)\n\.',
        ]
        
        question_nums = set()
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.MULTILINE | re.DOTALL)
            for match in matches:
                num = int(match)
                if 1 <= num <= 50:
                    question_nums.add(num)
        
        return sorted(list(question_nums))

def cut_page4_by_questions():
    """Cut page 4 image using detected question numbers"""
    
    # Get question numbers from PDF
    pdf_path = "question_images/page_4.pdf"
    question_numbers = get_question_numbers_from_pdf(pdf_path)
    
    print(f"Detected question numbers: {question_numbers}")
    
    if not question_numbers:
        print("No question numbers found")
        return
    
    # Convert PDF page to high-res image
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom
    
    img_path = "question_images/page_4_temp.png"
    pix.save(img_path)
    doc.close()
    
    # Open image for cropping
    img = Image.open(img_path)
    print(f"Image size: {img.width} x {img.height}")
    
    # Estimate question positions based on image analysis
    # Divide image into equal sections based on number of questions
    num_questions = len(question_numbers)
    question_height = img.height // num_questions
    
    print(f"Cutting into {num_questions} questions...")
    
    for i, q_num in enumerate(question_numbers):
        # Calculate boundaries
        y_start = i * question_height
        y_end = (i + 1) * question_height if i < num_questions - 1 else img.height
        
        # Add padding
        y_start_padded = max(0, y_start - 30)
        y_end_padded = min(img.height, y_end + 10)
        
        # Crop question
        question_img = img.crop((0, y_start_padded, img.width, y_end_padded))
        
        # Save with actual question number
        question_path = f"question_images/4-{q_num}.png"
        question_img.save(question_path)
        
        print(f"Created: {question_path} (size: {question_img.width}x{question_img.height})")
    
    # Clean up temp image
    import os
    os.remove(img_path)
    
    print(f"\nSuccessfully created {len(question_numbers)} question images")

if __name__ == "__main__":
    cut_page4_by_questions()