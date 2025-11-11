import fitz
from PIL import Image
import numpy as np
import re
import os

def find_question_numbers(pdf_path):
    """Find question numbers and their positions in a PDF"""
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)
    
    blocks = page.get_text("dict")
    question_positions = []
    
    for block in blocks["blocks"]:
        if "lines" in block:
            for line in block["lines"]:
                for span in line["spans"]:
                    text = span["text"].strip()
                    if re.match(r'^\d+\.$', text):
                        x = span["bbox"][0]
                        y = span["bbox"][1]
                        question_num = text.replace('.', '')
                        question_positions.append((int(question_num), x, y))
    
    doc.close()
    return sorted(question_positions, key=lambda x: x[0])

def find_footer_patterns(pdf_path):
    """Find footer text patterns"""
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
                
                for pattern in footer_patterns:
                    if re.search(pattern, line_text.lower()):
                        line_y = line["bbox"][1]
                        footer_y_positions.append(line_y)
                        break
    
    doc.close()
    return min(footer_y_positions) if footer_y_positions else None

def cut_questions_from_page(page_num):
    """Cut all questions from a single page"""
    pdf_path = f"question_images/page_{page_num}.pdf"
    
    if not os.path.exists(pdf_path):
        print(f"Page {page_num} not found")
        return []
    
    print(f"\n=== Processing Page {page_num} ===")
    
    # Find questions
    questions = find_question_numbers(pdf_path)
    if not questions:
        print(f"No questions found on page {page_num}")
        return []
    
    print(f"Found questions: {[q[0] for q in questions]}")
    
    # Find footer
    footer_start_y = find_footer_patterns(pdf_path)
    
    # Convert to image
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
    
    img_path = f"question_images/temp_page_{page_num}.png"
    pix.save(img_path)
    
    img = Image.open(img_path)
    gray = img.convert('L')
    img_array = np.array(gray)
    
    # Set end boundary (remove footer if found)
    if footer_start_y:
        current_bottom = int(footer_start_y * 2) - 8
        print(f"Footer detected, ending at Y={current_bottom/2}")
    else:
        current_bottom = img.height
    
    created_files = []
    
    # Process questions in reverse order
    questions_reverse = sorted(questions, key=lambda x: x[0], reverse=True)
    
    for q_num, x, y in questions_reverse:
        q_y = int(y * 2)  # Convert to 2x scaled image
        
        # Find white line above this question
        current_y = q_y - 2
        
        while current_y > 0:
            line = img_array[current_y, :]
            dark_pixels = np.sum(line < 200)
            
            if dark_pixels == 0:  # Completely white line
                # Cut 4 pixels above the white line
                cut_y = current_y - 4
                
                # Create PDF for this question
                new_doc = fitz.open()
                new_page = new_doc.new_page(width=page.rect.width, height=(current_bottom - cut_y) / 2)
                
                source_rect = fitz.Rect(0, cut_y / 2, page.rect.width, current_bottom / 2)
                new_page.show_pdf_page(fitz.Rect(0, 0, page.rect.width, (current_bottom - cut_y) / 2), doc, 0, clip=source_rect)
                
                output_file = f"question_images/page_{page_num}_q_{q_num}.pdf"
                new_doc.save(output_file)
                new_doc.close()
                
                created_files.append(output_file)
                print(f"  Created Q{q_num}: {output_file}")
                
                # Update current bottom for next cut
                current_bottom = cut_y
                break
            
            current_y -= 2
    
    doc.close()
    os.remove(img_path)
    
    return created_files

def process_all_pages():
    """Process all 23 pages"""
    all_created_files = []
    
    for page_num in range(1, 24):  # Pages 1 to 23
        try:
            files = cut_questions_from_page(page_num)
            all_created_files.extend(files)
        except Exception as e:
            print(f"Error processing page {page_num}: {e}")
    
    print(f"\n=== SUMMARY ===")
    print(f"Total questions extracted: {len(all_created_files)}")
    print("Files created:")
    for file in all_created_files:
        print(f"  {file}")

if __name__ == "__main__":
    process_all_pages()