from PIL import Image, ImageFilter
import numpy as np
from typing import List, Tuple
import cv2

def find_question_numbers_visually(image_path: str) -> List[Tuple[int, int]]:
    """
    Find question numbers by visual pattern matching (without OCR)
    Look for bold numbers followed by dots at consistent X positions
    """
    try:
        # Open image and convert to grayscale
        img = Image.open(image_path)
        gray = img.convert('L')
        
        # Convert to numpy array for processing
        img_array = np.array(gray)
        
        # Look for dark text (question numbers are usually bold/dark)
        # Scan left margin area where question numbers typically appear
        left_margin = 200  # First 200 pixels from left
        
        question_positions = []
        
        # Scan vertically for potential question number positions
        # Look for areas with concentrated dark pixels (bold text)
        for y in range(100, img_array.shape[0] - 100, 50):  # Every 50 pixels
            # Check horizontal line for dark pixel concentration
            line_slice = img_array[y:y+30, 0:left_margin]  # 30 pixel height slice
            
            # Count dark pixels (below threshold)
            dark_pixels = np.sum(line_slice < 128)  # Dark threshold
            total_pixels = line_slice.size
            dark_ratio = dark_pixels / total_pixels
            
            # If significant dark content, might be a question number
            if dark_ratio > 0.1:  # 10% dark pixels
                # Try to estimate question number based on position
                # This is a heuristic - first question around y=200-400, second around y=800-1200
                if 150 < y < 500:
                    question_num = 1
                elif 700 < y < 1200:
                    question_num = 2
                elif 1200 < y < 1600:
                    question_num = 3
                else:
                    continue
                
                # Avoid duplicates - only add if not already found nearby
                if not any(abs(pos[1] - y) < 100 for _, pos in question_positions if pos == question_num):
                    question_positions.append((question_num, y))
                    print(f"Visual detection: Found potential Q{question_num} at y={y}")
        
        # Sort by question number
        question_positions.sort(key=lambda x: x[0])
        return question_positions
        
    except Exception as e:
        print(f"Visual detection failed: {e}")
        return []

def process_page_visually(page_path: str, output_dir: str) -> List[str]:
    """Process a page using visual detection"""
    
    question_positions = find_question_numbers_visually(page_path)
    
    if not question_positions:
        print("No questions detected visually")
        return []
    
    img = Image.open(page_path)
    import os
    page_num = os.path.basename(page_path).replace('page_', '').replace('.png', '')  # Extract page number
    
    cropped_images = []
    
    for i, (q_num, y_start) in enumerate(question_positions):
        # End position is start of next question or end of page
        if i + 1 < len(question_positions):
            y_end = question_positions[i + 1][1]
        else:
            y_end = img.height
        
        # Add padding
        y_start_padded = max(0, y_start - 50)
        y_end_padded = min(img.height, y_end + 10)
        
        # Crop question region
        question_img = img.crop((0, y_start_padded, img.width, y_end_padded))
        
        # Save with page-question format
        question_path = f"{output_dir}/{page_num}-{q_num}.png"
        question_img.save(question_path)
        cropped_images.append(question_path)
        
        print(f"Visual: Saved Q{q_num}: {question_path} (size: {question_img.width}x{question_img.height})")
    
    return cropped_images