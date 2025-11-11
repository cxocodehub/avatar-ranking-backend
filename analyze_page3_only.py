from PIL import Image
import numpy as np

def analyze_page15_questions():
    """Analyze page 15 specifically to identify question numbers"""
    
    img = Image.open("question_images/page_15.png")
    gray = img.convert('L')
    img_array = np.array(gray)
    
    print("=== Page 15 Question Analysis ===")
    
    # Focus on areas where questions typically appear (after headers)
    # Skip header area (y=0-300) and focus on content area
    content_start = 300
    
    # Look for distinct dark content regions that could be question numbers
    question_regions = []
    
    # Scan in larger steps to find major content blocks
    for y in range(content_start, img_array.shape[0] - 100, 50):
        # Check left margin for question numbers (first 100 pixels)
        region = img_array[y:y+30, 0:100]
        dark_pixels = np.sum(region < 120)
        
        if dark_pixels > 15:  # Significant dark content
            question_regions.append((y, dark_pixels))
    
    print(f"Found {len(question_regions)} potential question areas:")
    for y, dark_count in question_regions:
        print(f"  y={y}: {dark_count} dark pixels")
    
    # Group nearby regions and estimate question count
    if not question_regions:
        print("No questions detected in page 3")
        return
    
    # Simple clustering - group regions within 200 pixels of each other
    question_groups = []
    current_group = [question_regions[0]]
    
    for i in range(1, len(question_regions)):
        y_curr, _ = question_regions[i]
        y_prev, _ = question_regions[i-1]
        
        if y_curr - y_prev < 200:  # Same question
            current_group.append(question_regions[i])
        else:  # New question
            question_groups.append(current_group)
            current_group = [question_regions[i]]
    
    question_groups.append(current_group)  # Add last group
    
    print(f"\n=== Estimated Questions in Page 15 ===")
    print(f"Number of questions: {len(question_groups)}")
    
    for i, group in enumerate(question_groups, 1):
        y_start = group[0][0]
        y_end = group[-1][0]
        total_dark = sum(dark for _, dark in group)
        print(f"Question {i}: y={y_start}-{y_end} ({total_dark} total dark pixels)")

if __name__ == "__main__":
    analyze_page15_questions()