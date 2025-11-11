import fitz
from PIL import Image
import numpy as np
from typing import List, Tuple

def find_question_positions_visually(pdf_path: str, target_questions: List[int]) -> List[Tuple[int, int]]:
    """Find Y positions of specific question numbers by visual analysis"""
    
    # Convert PDF to image
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
    
    img_path = "question_images/temp_analysis.png"
    pix.save(img_path)
    doc.close()
    
    # Analyze image for dark content (question numbers)
    img = Image.open(img_path)
    gray = img.convert('L')
    img_array = np.array(gray)
    
    print(f"Analyzing image for questions: {target_questions}")
    
    # Find areas with significant dark content in left margin
    question_positions = []
    left_margin = 200
    
    # Scan for dark regions that could be question numbers
    dark_regions = []
    for y in range(50, img_array.shape[0] - 50, 20):
        region = img_array[y:y+30, 0:left_margin]
        dark_pixels = np.sum(region < 120)
        
        if dark_pixels > 30:  # Significant dark content
            dark_regions.append((y, dark_pixels))
    
    # Sort by Y position and group into clusters
    dark_regions.sort(key=lambda x: x[0])
    
    # Group nearby regions (within 100 pixels)
    clusters = []
    if dark_regions:
        current_cluster = [dark_regions[0]]
        
        for i in range(1, len(dark_regions)):
            y_curr, _ = dark_regions[i]
            y_prev, _ = dark_regions[i-1]
            
            if y_curr - y_prev < 100:
                current_cluster.append(dark_regions[i])
            else:
                clusters.append(current_cluster)
                current_cluster = [dark_regions[i]]
        
        clusters.append(current_cluster)
    
    # Map clusters to target questions
    print(f"Found {len(clusters)} potential question areas")
    
    for i, cluster in enumerate(clusters):
        if i < len(target_questions):
            q_num = target_questions[i]
            y_pos = cluster[0][0]  # Use first Y position in cluster
            question_positions.append((q_num, y_pos))
            print(f"Mapped Q{q_num} to Y position {y_pos}")
    
    # Clean up
    import os
    os.remove(img_path)
    
    return question_positions

def cut_page4_simple():
    """Cut page 4 using visual position detection"""
    
    pdf_path = "question_images/page_4.pdf"
    target_questions = [3, 4, 5, 6, 7]  # From our earlier detection
    
    # Find positions
    question_positions = find_question_positions_visually(pdf_path, target_questions)
    
    if not question_positions:
        print("No question positions found")
        return
    
    # Convert PDF to image for cutting
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
    
    img_path = "question_images/page_4_cut.png"
    pix.save(img_path)
    doc.close()
    
    img = Image.open(img_path)
    print(f"Cutting image: {img.width} x {img.height}")
    
    # Cut questions
    for i, (q_num, y_pos) in enumerate(question_positions):
        # Start: 30 pixels above question number
        y_start = max(0, y_pos - 30)
        
        # End: start of next question or end of image
        if i + 1 < len(question_positions):
            next_y = question_positions[i + 1][1]
            y_end = next_y - 30
        else:
            y_end = img.height
        
        # Ensure valid coordinates
        if y_end <= y_start:
            y_end = y_start + 200  # Minimum height
        
        # Crop
        question_img = img.crop((0, y_start, img.width, y_end))
        
        # Save
        question_path = f"question_images/4-{q_num}.png"
        question_img.save(question_path)
        
        print(f"Created Q{q_num}: y={y_start}-{y_end}, size={question_img.width}x{question_img.height}")
    
    # Clean up
    import os
    os.remove(img_path)

if __name__ == "__main__":
    cut_page4_simple()