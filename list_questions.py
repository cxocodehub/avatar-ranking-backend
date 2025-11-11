import os
from PIL import Image
import numpy as np

def analyze_page_for_questions(page_path):
    """Analyze a page to identify question numbers without cutting"""
    
    page_num = os.path.basename(page_path).replace('page_', '').replace('.png', '')
    
    try:
        img = Image.open(page_path)
        gray = img.convert('L')
        img_array = np.array(gray)
        
        print(f"\n=== Page {page_num} Analysis ===")
        print(f"Dimensions: {img_array.shape[1]} x {img_array.shape[0]}")
        
        # Look for dark content in left margin (where question numbers appear)
        left_margin = 200
        
        # Find areas with concentrated dark pixels (potential question numbers)
        potential_questions = []
        
        # Scan vertically for dark regions
        for y in range(50, img_array.shape[0] - 50, 20):  # Every 20 pixels
            # Check small horizontal slice for dark content
            region = img_array[y:y+20, 0:left_margin]
            dark_pixels = np.sum(region < 100)  # Very dark threshold
            
            if dark_pixels > 20:  # Significant dark content
                # Estimate question number based on position
                if y < img_array.shape[0] * 0.2:
                    q_estimate = "Instructions/Header"
                elif y < img_array.shape[0] * 0.4:
                    q_estimate = "Q1"
                elif y < img_array.shape[0] * 0.6:
                    q_estimate = "Q1-Q2"
                elif y < img_array.shape[0] * 0.8:
                    q_estimate = "Q2"
                else:
                    q_estimate = "Q2-Q3"
                
                potential_questions.append((y, dark_pixels, q_estimate))
        
        # Group nearby positions and identify distinct questions
        if potential_questions:
            print("Dark content areas (potential questions):")
            for y, dark_count, estimate in potential_questions[:10]:  # Show top 10
                print(f"  y={y}: {dark_count} dark pixels - likely {estimate}")
        else:
            print("No significant dark content found - likely instruction page")
            
        return potential_questions
        
    except Exception as e:
        print(f"Error analyzing page {page_num}: {e}")
        return []

def list_all_page_questions():
    """List questions found in all pages"""
    
    question_dir = "question_images"
    
    # Get all page files
    page_files = []
    for f in os.listdir(question_dir):
        if f.startswith('page_') and f.endswith('.png'):
            page_files.append(f)
    
    page_files.sort(key=lambda x: int(x.replace('page_', '').replace('.png', '')))
    
    print("=== Question Analysis for All Pages ===")
    
    for page_file in page_files:
        page_path = os.path.join(question_dir, page_file)
        analyze_page_for_questions(page_path)

if __name__ == "__main__":
    list_all_page_questions()