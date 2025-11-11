import fitz
from PIL import Image
import numpy as np
from typing import List, Tuple

def find_all_question_positions(pdf_path: str) -> List[Tuple[int, int]]:
    """Find Y positions of all question numbers by scanning the image"""
    
    # Convert PDF to image
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
    
    img_path = "question_images/temp_scan.png"
    pix.save(img_path)
    doc.close()
    
    # Analyze image for question number positions
    img = Image.open(img_path)
    gray = img.convert('L')
    img_array = np.array(gray)
    
    print("Scanning for all question positions...")
    
    # Look for dark content in left margin (question numbers)
    question_candidates = []
    left_margin = 150
    
    # Scan every 10 pixels for dark regions
    for y in range(100, img_array.shape[0] - 100, 10):
        region = img_array[y:y+20, 0:left_margin]
        dark_pixels = np.sum(region < 100)
        
        if dark_pixels > 20:  # Significant dark content
            question_candidates.append((y, dark_pixels))
    
    # Group nearby candidates and find distinct question positions
    question_positions = []
    target_questions = [3, 4, 5, 6, 7]  # Known questions from PDF text
    
    # Divide image into sections for each question
    if question_candidates:
        # Sort candidates by Y position
        question_candidates.sort(key=lambda x: x[0])
        
        # Estimate positions for each question
        total_height = img_array.shape[0]
        section_height = total_height // len(target_questions)
        
        for i, q_num in enumerate(target_questions):
            # Look for dark content in this question's section
            section_start = i * section_height
            section_end = (i + 1) * section_height
            
            # Find the darkest region in this section
            best_y = None
            max_dark = 0
            
            for y, dark_count in question_candidates:
                if section_start <= y <= section_end and dark_count > max_dark:
                    max_dark = dark_count
                    best_y = y
            
            if best_y:
                question_positions.append((q_num, best_y))
                print(f"Found Q{q_num} at Y position {best_y}")
    
    # Clean up
    import os
    os.remove(img_path)
    
    return question_positions

def cut_from_bottom_to_top():
    """Cut page 4 from bottom to top using actual question positions"""
    
    pdf_path = "question_images/page_4.pdf"
    
    # Find all question positions
    question_positions = find_all_question_positions(pdf_path)
    
    if not question_positions:
        print("No question positions found")
        return
    
    # Sort by question number (reverse order for bottom-to-top cutting)
    question_positions.sort(key=lambda x: x[0], reverse=True)
    print(f"Cutting order: {[q[0] for q in question_positions]}")
    
    # Convert PDF to image
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
    
    img_path = "question_images/page_4_final.png"
    pix.save(img_path)
    doc.close()
    
    img = Image.open(img_path)
    print(f"Image size: {img.width} x {img.height}")
    
    # Cut from bottom to top
    current_bottom = img.height
    
    for i, (q_num, y_pos) in enumerate(question_positions):
        # Cut 2 pixels above the question number line
        cut_y = max(0, y_pos - 2)
        
        # This question goes from cut_y to current_bottom
        question_img = img.crop((0, cut_y, img.width, current_bottom))
        
        # Save
        question_path = f"question_images/4-{q_num}.png"
        question_img.save(question_path)
        
        print(f"Cut Q{q_num}: y={cut_y} to {current_bottom}, size={question_img.width}x{question_img.height}")
        
        # Update bottom for next question
        current_bottom = cut_y
    
    # Clean up
    import os
    os.remove(img_path)
    
    print("Bottom-to-top cutting completed!")

if __name__ == "__main__":
    cut_from_bottom_to_top()