import fitz
from PIL import Image
import numpy as np

def check_footer():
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
    
    # Q7 starts at Y=628.2 (PDF), which is Y=1256 in 2x image
    q7_start = int(628.2 * 2)
    
    # Check bottom portion for footer content
    print("Checking bottom 200 pixels for footer content:")
    
    for y in range(img.height - 200, img.height, 10):
        line = img_array[y, :]
        dark_pixels = np.sum(line < 200)
        
        if dark_pixels > 10:  # Found text/content
            print(f"Content found at Y={y} (PDF Y={y/2}): {dark_pixels} dark pixels")
    
    # Find last line with significant content
    last_content_y = None
    for y in range(img.height - 1, q7_start, -1):
        line = img_array[y, :]
        dark_pixels = np.sum(line < 200)
        
        if dark_pixels > 20:  # Significant content
            last_content_y = y
            break
    
    if last_content_y:
        print(f"Last significant content at Y={last_content_y} (PDF Y={last_content_y/2})")
        
        # Find white space after last content
        for y in range(last_content_y + 1, img.height):
            line = img_array[y, :]
            dark_pixels = np.sum(line < 200)
            
            if dark_pixels == 0:  # White line
                print(f"White space starts at Y={y} (PDF Y={y/2})")
                print(f"Suggested cut for Q7: Y={y + 4} (PDF Y={(y+4)/2})")
                break
    
    doc.close()
    import os
    os.remove(img_path)

if __name__ == "__main__":
    check_footer()