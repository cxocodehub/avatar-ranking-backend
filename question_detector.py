import pytesseract
from PIL import Image
import re
from typing import List, Tuple

def find_question_boundaries(image_path: str) -> List[Tuple[int, Tuple[int, int]]]:
    """
    Find question boundaries using OCR
    Returns: List of (question_number, (y_start, y_end))
    """
    try:
        # OCR to get text with bounding boxes
        img = Image.open(image_path)
        
        # Get OCR data with bounding boxes
        ocr_data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
        
        question_positions = []
        
        # Look for question number patterns
        for i, text in enumerate(ocr_data['text']):
            if text.strip():
                # Match patterns like "1.", "2.", "10.", etc at start of line
                match = re.match(r'^(\d+)\.?$', text.strip())
                if match:
                    question_num = int(match.group(1))
                    y_pos = ocr_data['top'][i]
                    
                    # Only consider reasonable question numbers (1-50)
                    if 1 <= question_num <= 50:
                        question_positions.append((question_num, y_pos))
        
        # Sort by y position (top to bottom)
        question_positions.sort(key=lambda x: x[1])
        
        # Create boundaries
        boundaries = []
        for i, (q_num, y_pos) in enumerate(question_positions):
            y_start = y_pos
            
            # End position is start of next question or end of page
            if i + 1 < len(question_positions):
                y_end = question_positions[i + 1][1]
            else:
                y_end = img.height
            
            # Only include if reasonable height (at least 100 pixels)
            if y_end - y_start > 100:
                boundaries.append((q_num, (y_start, y_end)))
        
        return boundaries
        
    except Exception as e:
        print(f"OCR failed for {image_path}: {e}")
        return []

def fallback_simple_split(image_path: str, page_num: int) -> List[Tuple[int, Tuple[int, int]]]:
    """Fallback to simple split if OCR fails"""
    img = Image.open(image_path)
    
    # Skip first few pages (likely instructions)
    if page_num < 3:
        return []
    
    # Simple 2-question split for other pages
    height = img.height
    mid_point = height // 2
    
    return [
        (1, (0, mid_point)),
        (2, (mid_point, height))
    ]