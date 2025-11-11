import fitz
from PIL import Image
import numpy as np
from typing import List, Tuple

def find_white_space_above(img_array: np.ndarray, start_y: int) -> int:
    """Find completely white line above the given Y position, going up 2 pixels at a time"""
    
    height, width = img_array.shape
    
    # Start from 2 pixels above start_y and move up 2 pixels at a time
    current_y = start_y - 2
    
    while current_y > 0:
        # Check if this line is completely white
        line = img_array[current_y, :]
        white_pixels = np.sum(line > 200)  # Light pixels (white/near-white)
        total_pixels = len(line)
        white_ratio = white_pixels / total_pixels
        
        # If line is 95%+ white (completely white), make cut here
        if white_ratio >= 0.95:
            print(f"  Found white line at Y={current_y} (white ratio: {white_ratio:.2f})")
            return current_y
        
        # Move up 2 pixels and continue searching
        current_y -= 2
        
        # Safety check - don't go too far up
        if start_y - current_y > 200:
            print(f"  Searched 200 pixels up, using Y={current_y}")
            return current_y
    
    # If reached top, return 0
    print(f"  Reached top of image, using Y=0")
    return 0

def find_all_question_positions(pdf_path: str) -> List[Tuple[int, int]]:
    """Find Y positions of all question numbers"""
    
    # Convert PDF to image
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
    
    img_path = "question_images/temp_scan.png"
    pix.save(img_path)
    doc.close()
    
    # Analyze image
    img = Image.open(img_path)
    gray = img.convert('L')
    img_array = np.array(gray)
    
    print("Scanning for question positions...")
    
    # Find dark content regions (question numbers)
    question_candidates = []
    left_margin = 150
    
    for y in range(100, img_array.shape[0] - 100, 10):
        region = img_array[y:y+20, 0:left_margin]
        dark_pixels = np.sum(region < 100)
        
        if dark_pixels > 20:
            question_candidates.append((y, dark_pixels))
    
    # Map to known questions
    question_positions = []
    target_questions = [3, 4, 5, 6, 7]
    
    if question_candidates:
        question_candidates.sort(key=lambda x: x[0])
        total_height = img_array.shape[0]
        section_height = total_height // len(target_questions)
        
        for i, q_num in enumerate(target_questions):
            section_start = i * section_height
            section_end = (i + 1) * section_height
            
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

def cut_above_each_question():
    """Cut above each question: 7, then 6, then 5, then 4, then 3"""
    
    pdf_path = "question_images/page_4.pdf"
    
    # Find question positions
    question_positions = find_all_question_positions(pdf_path)
    
    if not question_positions:
        print("No question positions found")
        return
    
    # Sort by question number (reverse for cutting from Q7 down)
    question_positions.sort(key=lambda x: x[0], reverse=True)
    print(f"Will find cuts above: {[q[0] for q in question_positions]}")
    
    # Convert PDF to image and keep doc open
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
    
    img_path = "question_images/page_4_final.png"
    pix.save(img_path)
    
    img = Image.open(img_path)
    gray = img.convert('L')
    img_array = np.array(gray)
    
    print(f"Image size: {img.width} x {img.height}")
    
    # Find all cut positions first
    cuts_made = []
    
    for q_num, y_pos in question_positions:
        print(f"\nFinding cut above Q{q_num} at Y={y_pos}")
        
        # Start 2 pixels above question number
        initial_cut_y = max(0, y_pos - 2)
        
        # Find white space above this position
        white_space_y = find_white_space_above(img_array, initial_cut_y)
        cuts_made.append((q_num, white_space_y))
        print(f"Will cut above Q{q_num} at Y={white_space_y}")
    
    # Sort cuts by Y position (top to bottom) for proper cropping
    cuts_made.sort(key=lambda x: x[1])
    
    print(f"\nCutting in Y order: {[(q, y) for q, y in cuts_made]}")
    
    # Crop questions using the cuts
    for i, (q_num, cut_y) in enumerate(cuts_made):
        # Question goes from this cut to next cut (or end of image)
        y_start = cut_y
        
        if i + 1 < len(cuts_made):
            y_end = cuts_made[i + 1][1]  # Next cut position
        else:
            y_end = img.height  # Last question goes to end
        
        # Create new PDF with cropped area
        new_doc = fitz.open()
        new_page = new_doc.new_page(width=page.rect.width, height=(y_end - y_start) / 2)  # Divide by 2 due to 2x scaling
        
        # Copy the cropped area to new page
        source_rect = fitz.Rect(0, y_start / 2, page.rect.width, y_end / 2)  # Divide by 2 due to 2x scaling
        new_page.show_pdf_page(fitz.Rect(0, 0, page.rect.width, (y_end - y_start) / 2), doc, 0, clip=source_rect)
        
        # Save as PDF
        question_path = f"question_images/4-{q_num}.pdf"
        new_doc.save(question_path)
        new_doc.close()
        
        print(f"Created Q{q_num}: y={y_start} to {y_end}, height={(y_end - y_start)}px")
    
    # Clean up
    doc.close()
    import os
    os.remove(img_path)
    
    print("\nCutting above questions completed!")

if __name__ == "__main__":
    cut_above_each_question()