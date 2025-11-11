import fitz
from PIL import Image
import numpy as np

def cut_question_7():
    pdf_path = "question_images/page_4.pdf"
    
    # Convert PDF to image
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
    
    img_path = "question_images/temp.png"
    pix.save(img_path)
    
    img = Image.open(img_path)
    gray = img.convert('L')
    img_array = np.array(gray)
    
    # Q7 is at Y=628.2 in PDF, which is Y=1256.4 in 2x scaled image
    q7_y = int(628.2 * 2)
    print(f"Question 7 found at Y={q7_y} (PDF Y={q7_y/2})")
    
    # Find white line above Q7 (moving upward)
    current_y = q7_y - 2
    
    while current_y > 0:
        line = img_array[current_y, :]
        dark_pixels = np.sum(line < 200)
        
        if dark_pixels == 0:  # Completely white line
            white_line_y = current_y
            print(f"White line found at Y={white_line_y} (PDF Y={white_line_y/2})")
            
            # Cut 4 pixels above the white line (further upward)
            cut_y = white_line_y - 4
            print(f"Cutting 4 pixels above white line at Y={cut_y} (PDF Y={cut_y/2})")
            
            # Create PDF with Q7
            new_doc = fitz.open()
            new_page = new_doc.new_page(width=page.rect.width, height=(img.height - cut_y) / 2)
            
            source_rect = fitz.Rect(0, cut_y / 2, page.rect.width, img.height / 2)
            new_page.show_pdf_page(fitz.Rect(0, 0, page.rect.width, (img.height - cut_y) / 2), doc, 0, clip=source_rect)
            
            new_doc.save("question_images/question_7.pdf")
            new_doc.close()
            print("Created question_7.pdf")
            break
        
        current_y -= 2
    
    doc.close()
    import os
    os.remove(img_path)

if __name__ == "__main__":
    cut_question_7()