from pattern_search import extract_questions_by_pattern

def test_pattern_search():
    """Test actual pattern search for '1.' and '2.' with white space detection"""
    
    page_path = "question_images/page_3.png"
    output_dir = "question_images"
    
    print("=== Testing Pattern Search on Page 3 ===")
    print("Looking for actual '1.' and '2.' patterns with white space...")
    
    # Delete existing files first
    import os
    import glob
    for f in glob.glob(f"{output_dir}/3-*.png"):
        os.remove(f)
        print(f"Deleted {f}")
    
    cropped_images = extract_questions_by_pattern(page_path, output_dir)
    
    if cropped_images:
        print(f"\nSuccessfully found and extracted {len(cropped_images)} questions:")
        for img_path in cropped_images:
            print(f"  - {img_path}")
    else:
        print("\nNo question patterns detected")

if __name__ == "__main__":
    test_pattern_search()