import os
from smart_question_detector import crop_questions_by_detected_numbers, find_questions_by_pattern
from manual_boundaries import get_manual_boundaries

def test_smart_question_detection():
    output_dir = "question_images"
    
    # Test on page 3 which has bold "1." and "2." questions
    test_pages = [3]  # Page 3 has bold question numbers
    
    for page_num in test_pages:
        page_img_path = f"{output_dir}/page_{page_num}.png"
        
        if not os.path.exists(page_img_path):
            print(f"Page image {page_img_path} not found")
            continue
            
        print(f"\n=== Processing Page {page_num} ===")
        
        # Try smart detection first
        cropped_images = crop_questions_by_detected_numbers(page_img_path, output_dir)
        
        if not cropped_images:
            print(f"Smart detection failed for page {page_num}, using manual boundaries")
            # Fallback to manual boundaries
            boundaries = get_manual_boundaries(page_num)
            if boundaries:
                from PIL import Image
                img = Image.open(page_img_path)
                
                for q_num, (y_start, y_end) in boundaries:
                    y_start_padded = max(0, y_start - 50)
                    y_end_padded = min(img.height, y_end + 10)
                    
                    question_img = img.crop((0, y_start_padded, img.width, y_end_padded))
                    question_path = f"{output_dir}/{page_num}-{q_num}.png"
                    question_img.save(question_path)
                    print(f"Manual: Saved Q{q_num}: {question_path}")

if __name__ == "__main__":
    test_smart_question_detection()