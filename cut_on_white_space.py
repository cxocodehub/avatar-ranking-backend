import fitz
from PIL import Image
import numpy as np
from typing import List, Tuple

def find_white_space_above(img_array: np.ndarray, start_y: int) -> int:
    """Find white space line above the given Y position"""
    
    height, width = img_array.shape
    
    # Start from start_y and move up to find white space
    for y in range(start_y, max(0, start_y - 100), -1):  # Search up to 100 pixels up
        if y < 0:
            return 0
            
        # Check if this line is mostly white (empty)
        line = img_array[y, :]
        white_pixels = np.sum(line > 200)  # Light pixels (white/near-white)
        total_pixels = len(line)
        white_ratio = white_pixels / total_pixels
        
        # If line is 90%+ white, it's a good place to cut
        if white_ratio > 0.9:
            print(f"  Found white space at Y={y} (white ratio: {white_ratio:.2f})")
            return y
    
    # If no white space found, return original position
    print(f"  No white space found above Y={start_y}, using original position")
    return start_y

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

def cut_on_white_space():
    """Cut page 4 from bottom to top, ensuring cuts are made on white space"""
    
    pdf_path = "question_images/page_4.pdf"
    
    # Find question positions
    question_positions = find_all_question_positions(pdf_path)
    
    if not question_positions:
        print("No question positions found")
        return
    
    # Sort by question number (reverse for bottom-to-top)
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
    gray = img.convert('L')
    img_array = np.array(gray)
    
    print(f"Image size: {img.width} x {img.height}")
    print("Finding white space for cuts...")
    
    # Make cuts above each question, starting from Q7 down to Q3
    cuts_made = []  # Store (question_num, cut_y) for final cropping
    
    for i, (q_num, y_pos) in enumerate(question_positions):
        print(f"\nProcessing Q{q_num} at Y={y_pos}")
        
        # Start 2 pixels above question number
        initial_cut_y = max(0, y_pos - 2)
        
        # Find white space above this position
        white_space_y = find_white_space_above(img_array, initial_cut_y)
        
        # Crop question from white space to current bottom
        question_img = img.crop((0, white_space_y, img.width, current_bottom))
        
        # Save
        question_path = f"question_images/4-{q_num}.png"
        question_img.save(question_path)
        
        print(f"Cut Q{q_num}: y={white_space_y} to {current_bottom}, size={question_img.width}x{question_img.height}")
        
        # Update bottom for next question
        current_bottom = white_space_y
    
    # Clean up
    import os
    os.remove(img_path)
    
    print("\nWhite space cutting completed!")

if __name__ == "__main__":
    cut_on_white_space()