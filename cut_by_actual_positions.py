import PyPDF2
import re
import fitz
from PIL import Image
from typing import List, Tuple

def find_question_positions_in_pdf(pdf_path: str) -> List[Tuple[int, int]]:
    """Find question numbers and their Y positions in PDF"""
    
    # Open PDF and get text with coordinates
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)
    
    # Get text blocks with position information
    text_blocks = page.get_text("dict")
    
    question_positions = []
    
    # Look through all text blocks for question number patterns
    for block in text_blocks["blocks"]:
        if "lines" in block:
            for line in block["lines"]:
                for span in line["spans"]:
                    text = span["text"].strip()
                    
                    # Check if this text matches question number pattern
                    match = re.match(r'^(\d+)\.?$', text)
                    if match:
                        question_num = int(match.group(1))
                        if 1 <= question_num <= 50:
                            # Get Y position (top of the text)
                            y_pos = int(span["bbox"][1])  # bbox[1] is top Y coordinate
                            question_positions.append((question_num, y_pos))
                            print(f"Found Q{question_num} at Y position {y_pos}")
    
    doc.close()
    
    # Sort by question number
    question_positions.sort(key=lambda x: x[0])
    return question_positions

def cut_page4_by_actual_positions():
    """Cut page 4 using actual question number positions"""
    
    pdf_path = "question_images/page_4.pdf"
    
    # Find actual positions of question numbers
    question_positions = find_question_positions_in_pdf(pdf_path)
    
    if not question_positions:
        print("No question positions found")
        return
    
    print(f"Question positions: {question_positions}")
    
    # Convert PDF to image
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom
    
    img_path = "question_images/page_4_temp.png"
    pix.save(img_path)
    doc.close()
    
    # Open image
    img = Image.open(img_path)
    print(f"Image size: {img.width} x {img.height}")
    
    # Scale Y positions for 2x zoom
    scaled_positions = [(q_num, y_pos * 2) for q_num, y_pos in question_positions]
    
    # Cut questions using actual positions
    for i, (q_num, y_pos) in enumerate(scaled_positions):
        # Start: couple pixels above the question number
        y_start = max(0, y_pos - 30)
        
        # End: start of next question (or end of image)
        if i + 1 < len(scaled_positions):
            next_y = scaled_positions[i + 1][1]
            y_end = next_y - 30  # Stop before next question
        else:
            y_end = img.height  # Last question goes to end
        
        # Crop question
        question_img = img.crop((0, y_start, img.width, y_end))
        
        # Save with actual question number
        question_path = f"question_images/4-{q_num}.png"
        question_img.save(question_path)
        
        print(f"Created Q{q_num}: {question_path}")
        print(f"  Position: y={y_start} to {y_end}")
        print(f"  Size: {question_img.width}x{question_img.height}")
    
    # Clean up
    import os
    os.remove(img_path)

if __name__ == "__main__":
    cut_page4_by_actual_positions()