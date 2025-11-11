import pytesseract
from PIL import Image
import re
from typing import List, Tuple

def find_questions_by_pattern(image_path: str) -> List[Tuple[int, int]]:
    """
    Find question numbers and their Y positions by detecting "1.", "2.", "3." patterns
    Returns: List of (question_number, y_position) sorted by question number
    """
    try:
        img = Image.open(image_path)
        
        # Get OCR data with bounding boxes
        ocr_data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
        
        question_positions = []
        
        # Look for "number." patterns
        for i, text in enumerate(ocr_data['text']):
            text = text.strip()
            if text:
                # Match "1.", "2.", "10.", etc.
                match = re.match(r'^(\d+)\.$', text)
                if match:
                    question_num = int(match.group(1))
                    y_pos = ocr_data['top'][i]
                    x_pos = ocr_data['left'][i]
                    
                    # Only reasonable question numbers and positions
                    if 1 <= question_num <= 50 and x_pos < 200:  # Questions usually start near left margin
                        question_positions.append((question_num, y_pos))
                        print(f"Found Q{question_num} at y={y_pos}, x={x_pos}")
        
        # Sort by question number
        question_positions.sort(key=lambda x: x[0])
        return question_positions
        
    except Exception as e:
        print(f"OCR failed: {e}")
        return []

def crop_questions_by_detected_numbers(image_path: str, output_dir: str) -> List[str]:
    """
    Crop questions based on detected question numbers
    Returns list of created image paths
    """
    img = Image.open(image_path)
    question_positions = find_questions_by_pattern(image_path)
    
    if not question_positions:
        return []
    
    cropped_images = []
    
    for i, (q_num, y_start) in enumerate(question_positions):
        # End position is start of next question or end of page
        if i + 1 < len(question_positions):
            y_end = question_positions[i + 1][1]
        else:
            y_end = img.height
        
        # Add padding above question number
        y_start_padded = max(0, y_start - 50)
        y_end_padded = min(img.height, y_end + 10)
        
        # Crop question region
        question_img = img.crop((0, y_start_padded, img.width, y_end_padded))
        
        # Save with page-question format
        page_num = os.path.basename(image_path).replace('page_', '').replace('.png', '')
        question_path = f"{output_dir}/{page_num}-{q_num}.png"
        question_img.save(question_path)
        cropped_images.append(question_path)
        
        print(f"Saved Q{q_num}: {question_path} (size: {question_img.width}x{question_img.height})")
    
    return cropped_images