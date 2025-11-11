import fitz  # PyMuPDF
from PIL import Image
import os
from simple_question_detector import find_question_boundaries_by_numbers
from manual_boundaries import get_manual_boundaries

def test_pdf_to_question_images():
    # Create output directory
    output_dir = "question_images"
    os.makedirs(output_dir, exist_ok=True)
    
    # Clean up old question images (keep page images)
    import glob
    for f in glob.glob(f"{output_dir}/question_*_q*.png"):
        os.remove(f)
    
    # Open PDF
    pdf_path = "pdfs/test2024.pdf"
    doc = fitz.open(pdf_path)
    
    print(f"PDF has {len(doc)} pages")
    
    question_id = 1
    
    for page_num in range(len(doc)):  # Process all pages
        print(f"\nProcessing page {page_num + 1}...")
        
        # Convert page to image
        page = doc.load_page(page_num)
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom
        
        page_img_path = f"{output_dir}/page_{page_num + 1}.png"
        pix.save(page_img_path)
        print(f"Saved page image: {page_img_path}")
        
        # Open page image for cropping
        img = Image.open(page_img_path)
        print(f"Page image size: {img.width} x {img.height}")
        
        # Try OCR first, fallback to manual boundaries
        question_boundaries = find_question_boundaries_by_numbers(page_img_path)
        
        if not question_boundaries:
            # Fallback to manual boundaries
            question_boundaries = get_manual_boundaries(page_num + 1)
            if question_boundaries:
                print(f"Using manual boundaries for page {page_num + 1}")
            else:
                print(f"No questions found on page {page_num + 1} - likely instructions")
                continue
            
        for q_num, (y_start, y_end) in question_boundaries:
            # Add padding - more on top to capture question text above number
            y_start = max(0, y_start - 50)  # 50 pixels above question number
            y_end = min(img.height, y_end + 10)  # 10 pixels below
            
            # Crop question region
            question_img = img.crop((0, y_start, img.width, y_end))
            
            # Save cropped question
            question_path = f"{output_dir}/question_{question_id}_q{q_num}.png"
            question_img.save(question_path)
            
            print(f"Question {question_id} (Q{q_num}): {question_path} (size: {question_img.width}x{question_img.height})")
            question_id += 1
    
    doc.close()
    print(f"\nTotal questions extracted: {question_id - 1}")

if __name__ == "__main__":
    test_pdf_to_question_images()