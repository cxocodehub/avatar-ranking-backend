from visual_question_finder import process_page_visually

def test_visual_detection_page3():
    """Test visual detection on page 3"""
    
    page_path = "question_images/page_3.png"
    output_dir = "question_images"
    
    print("=== Testing Visual Detection on Page 3 ===")
    print("Looking for bold '1.' and '2.' patterns...")
    
    cropped_images = process_page_visually(page_path, output_dir)
    
    if cropped_images:
        print(f"\nSuccessfully extracted {len(cropped_images)} questions:")
        for img_path in cropped_images:
            print(f"  - {img_path}")
    else:
        print("\nNo questions detected")

if __name__ == "__main__":
    test_visual_detection_page3()