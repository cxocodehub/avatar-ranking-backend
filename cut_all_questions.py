import fitz
from PIL import Image
import numpy as np
import re

def find_footer_end(pdf_path):
    """Find Y position where footer content ends"""
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)
    
    blocks = page.get_text("dict")
    
    footer_patterns = [
        r'page \d+ of \d+',
        r'\d+/\d+/\d+-\d+',
        r'65/1/1-11'
    ]
    
    footer_y_positions = []
    
    for block in blocks["blocks"]:
        if "lines" in block:
            for line in block["lines"]:
                line_text = ""
                for span in line["spans"]:
                    line_text += span["text"]
                
                line_text = line_text.strip()
                
                # Check if this line matches footer patterns
                for pattern in footer_patterns:
                    if re.search(pattern, line_text.lower()):
                        line_y = line["bbox"][1]  # Top Y of line
                        footer_y_positions.append(line_y)
                        print(f"Footer found: '{line_text}' at Y={line_y}")
                        break
    
    doc.close()
    
    if footer_y_positions:
        # Return the topmost footer position (earliest Y where footer starts)
        return min(footer_y_positions)
    return None

def cut_all_questions():
    pdf_path = "question_images/page_4.pdf"
    
    # Question positions from earlier scan
    questions = {
        7: 628.2,
        6: 483.3,
        5: 377.0,
        4: 226.5,
        3: 91.2
    }
    
    # Find footer start position
    footer_start_y = find_footer_end(pdf_path)
    
    # Convert PDF to image
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
    
    img_path = "question_images/temp.png"
    pix.save(img_path)
    
    img = Image.open(img_path)
    gray = img.convert('L')
    img_array = np.array(gray)
    
    # Set Q7 end based on footer detection
    if footer_start_y:
        q7_end = int(footer_start_y * 2) - 8  # 4 pixels above footer in 2x image
        print(f"Q7 will end at Y={q7_end} (PDF Y={q7_end/2}) - footer removed")
    else:
        q7_end = img.height
        print("No footer detected, using full page")
    
    # Start with Q7 end
    current_bottom = q7_end
    
    # Process questions in reverse order: 7, 6, 5, 4, 3
    for q_num in [7, 6, 5, 4, 3]:
        q_y = int(questions[q_num] * 2)  # Convert to 2x scaled image
        print(f"\nProcessing Question {q_num} at Y={q_y} (PDF Y={q_y/2})")
        
        # Find white line above this question
        current_y = q_y - 2
        
        while current_y > 0:
            line = img_array[current_y, :]
            dark_pixels = np.sum(line < 200)
            
            if dark_pixels == 0:  # Completely white line
                white_line_y = current_y
                print(f"  White line found at Y={white_line_y} (PDF Y={white_line_y/2})")
                
                # Cut 4 pixels above the white line
                cut_y = white_line_y - 4
                print(f"  Cutting from Y={cut_y} to Y={current_bottom}")
                
                # Create PDF for this question (from cut to current bottom)
                new_doc = fitz.open()
                new_page = new_doc.new_page(width=page.rect.width, height=(current_bottom - cut_y) / 2)
                
                source_rect = fitz.Rect(0, cut_y / 2, page.rect.width, current_bottom / 2)
                new_page.show_pdf_page(fitz.Rect(0, 0, page.rect.width, (current_bottom - cut_y) / 2), doc, 0, clip=source_rect)
                
                new_doc.save(f"question_images/question_{q_num}.pdf")
                new_doc.close()
                print(f"  Created question_{q_num}.pdf")
                
                # Update current bottom for next cut
                current_bottom = cut_y
                break
            
            current_y -= 2
    
    doc.close()
    import os
    os.remove(img_path)
    print("\nAll questions cut with footer patterns removed!")

if __name__ == "__main__":
    cut_all_questions()