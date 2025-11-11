import pytesseract
from PIL import Image
import re
from typing import List, Tuple

def find_question_boundaries_by_numbers(image_path: str) -> List[Tuple[int, Tuple[int, int]]]:
    """
    Find question boundaries by detecting "1.", "2.", "3." patterns
    Returns: List of (question_number, (y_start, y_end))
    """
    try:
        img = Image.open(image_path)
        
        # Get OCR data with bounding boxes
        ocr_data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
        
        question_markers = []
        
        # Look for "number." patterns
        for i, text in enumerate(ocr_data['text']):
            text = text.strip()
            if text:
                # Match "1.", "2.", "10.", etc.
                match = re.match(r'^(\d+)\.$', text)
                if match:
                    question_num = int(match.group(1))
                    y_pos = ocr_data['top'][i]
                    
                    # Only reasonable question numbers
                    if 1 <= question_num <= 50:
                        question_markers.append((question_num, y_pos))
                        print(f"Found Q{question_num} at y={y_pos}")
        
        # Sort by question number (not y position, in case OCR order is mixed)
        question_markers.sort(key=lambda x: x[0])
        
        # Create boundaries
        boundaries = []
        for i, (q_num, y_pos) in enumerate(question_markers):
            y_start = y_pos
            
            # End is start of next question or end of page
            if i + 1 < len(question_markers):
                y_end = question_markers[i + 1][1]
            else:
                y_end = img.height
            
            # Minimum height check
            if y_end - y_start > 50:
                boundaries.append((q_num, (y_start, y_end)))
        
        return boundaries
        
    except Exception as e:
        print(f"OCR failed: {e}")
        return []