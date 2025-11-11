import fitz
from PIL import Image
import numpy as np

def check_cut_line():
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
    
    # Check the cut line at Y=1252
    cut_y = 1252
    line = img_array[cut_y, :]
    
    # Find dark pixels (text)
    dark_pixels = []
    for x in range(len(line)):
        if line[x] < 200:  # Dark pixel
            dark_pixels.append((x, line[x]))
    
    print(f"Cut line Y={cut_y} analysis:")
    print(f"Total pixels: {len(line)}")
    print(f"Dark pixels found: {len(dark_pixels)}")
    
    if dark_pixels:
        print("Dark pixel positions (X, brightness):")
        for x, brightness in dark_pixels[:10]:  # Show first 10
            print(f"  X={x}, brightness={brightness}")
        
        # Check if dark pixels are at the end
        last_dark_x = max(dark_pixels, key=lambda p: p[0])[0]
        print(f"Last dark pixel at X={last_dark_x}")
        print(f"Page width: {len(line)}")
        
        if last_dark_x > len(line) * 0.8:  # If dark pixels in last 20% of line
            print("WARNING: Text appears to be cut at the end of the line!")
    
    doc.close()
    import os
    os.remove(img_path)

if __name__ == "__main__":
    check_cut_line()