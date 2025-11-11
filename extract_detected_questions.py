from PIL import Image

def extract_questions_from_detected_positions():
    """Extract questions based on the actual detected dark pixel positions"""
    
    img = Image.open("question_images/page_3.png")
    
    # Based on debug scan results:
    # Q1: Heavy dark content around y=170-180
    # Q2: Heavy dark content around y=965-976
    
    detected_positions = [
        (1, 170),  # Question 1 at y=170
        (2, 965)   # Question 2 at y=965
    ]
    
    print("Extracting questions from actually detected positions...")
    
    for i, (q_num, y_start) in enumerate(detected_positions):
        # End position is start of next question or end of page
        if i + 1 < len(detected_positions):
            y_end = detected_positions[i + 1][1]
        else:
            y_end = img.height
        
        # Add padding above to capture any text before the question number
        y_start_padded = max(0, y_start - 30)
        y_end_padded = min(img.height, y_end + 10)
        
        # Crop question region
        question_img = img.crop((0, y_start_padded, img.width, y_end_padded))
        
        # Save with page-question format
        question_path = f"question_images/3-{q_num}.png"
        question_img.save(question_path)
        
        print(f"Extracted Q{q_num}: {question_path}")
        print(f"  Position: y={y_start_padded} to {y_end_padded}")
        print(f"  Size: {question_img.width}x{question_img.height}")
        print()

if __name__ == "__main__":
    extract_questions_from_detected_positions()