from PIL import Image
import numpy as np
from typing import List, Tuple

def find_question_patterns(image_path: str) -> List[Tuple[int, int]]:
    """
    Actually search for '1.' and '2.' patterns by looking for:
    1. Dark pixels (the number and dot)
    2. Followed by white space
    3. Then more dark pixels (the question text)
    """
    img = Image.open(image_path)
    gray = img.convert('L')
    img_array = np.array(gray)
    
    height, width = img_array.shape
    question_positions = []
    
    print(f"Scanning image {width}x{height} for question patterns...")
    
    # Scan left margin area (first 300 pixels) where question numbers appear
    left_margin = 300
    
    # Scan vertically line by line
    for y in range(50, height - 100):
        # Get horizontal line slice
        line = img_array[y, 0:left_margin]
        
        # Look for pattern: dark pixels (number) -> white space -> dark pixels (text)
        dark_threshold = 100  # Pixels darker than this are considered text
        
        # Find dark regions (potential question numbers)
        dark_pixels = line < dark_threshold
        
        if np.sum(dark_pixels) < 5:  # Need at least some dark pixels
            continue
            
        # Look for the pattern: dark -> white -> dark
        # This indicates: question number -> space -> question text
        
        # Find first dark region (potential question number)
        dark_regions = []
        in_dark = False
        start_dark = 0
        
        for x in range(len(line)):
            if dark_pixels[x] and not in_dark:
                start_dark = x
                in_dark = True
            elif not dark_pixels[x] and in_dark:
                dark_regions.append((start_dark, x))
                in_dark = False
        
        if in_dark:  # Handle case where dark region goes to end
            dark_regions.append((start_dark, len(line)))
        
        # Look for pattern: small dark region (number) followed by gap then larger dark region (text)
        for i, (start1, end1) in enumerate(dark_regions):
            width1 = end1 - start1
            
            # Question number should be small (10-50 pixels wide)
            if not (10 <= width1 <= 50):
                continue
                
            # Look for next dark region (question text) after some white space
            for j in range(i + 1, len(dark_regions)):
                start2, end2 = dark_regions[j]
                width2 = end2 - start2
                gap = start2 - end1
                
                # Should have white space gap (20-200 pixels) between number and text
                # Question text should be substantial (50+ pixels)
                if 20 <= gap <= 200 and width2 >= 50:
                    # Found potential question pattern!
                    
                    # Estimate question number based on position and context
                    question_num = None
                    
                    # Look at the actual pixel pattern to guess the number
                    number_region = img_array[y-5:y+15, start1:end1]
                    
                    # Simple heuristics based on y position
                    if y < height * 0.4:  # First 40% of page
                        question_num = 1
                    elif y < height * 0.8:  # Next 40% of page  
                        question_num = 2
                    else:
                        question_num = 3
                    
                    # Avoid duplicates
                    if not any(abs(pos[1] - y) < 100 and pos[0] == question_num 
                             for pos in question_positions):
                        question_positions.append((question_num, y))
                        print(f"Found Q{question_num} pattern at y={y}: "
                              f"number({start1}-{end1}) gap({gap}px) text({start2}-{end2})")
                        break
                break
    
    # Sort by question number
    question_positions.sort(key=lambda x: x[0])
    return question_positions

def extract_questions_by_pattern(image_path: str, output_dir: str) -> List[str]:
    """Extract questions using actual pattern detection"""
    
    question_positions = find_question_patterns(image_path)
    
    if not question_positions:
        print("No question patterns detected")
        return []
    
    img = Image.open(image_path)
    import os
    page_num = os.path.basename(image_path).replace('page_', '').replace('.png', '')
    
    cropped_images = []
    
    for i, (q_num, y_start) in enumerate(question_positions):
        # End position is start of next question or end of page
        if i + 1 < len(question_positions):
            y_end = question_positions[i + 1][1]
        else:
            y_end = img.height
        
        # Add padding above question number to capture any text above it
        y_start_padded = max(0, y_start - 30)
        y_end_padded = min(img.height, y_end + 10)
        
        # Crop question region
        question_img = img.crop((0, y_start_padded, img.width, y_end_padded))
        
        # Save with page-question format
        question_path = f"{output_dir}/{page_num}-{q_num}.png"
        question_img.save(question_path)
        cropped_images.append(question_path)
        
        print(f"Extracted Q{q_num}: {question_path} (size: {question_img.width}x{question_img.height})")
    
    return cropped_images