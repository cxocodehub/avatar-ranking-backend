import fitz
import re

def find_question_numbers():
    pdf_path = "question_images/page_4.pdf"
    
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)
    
    # Get all text blocks with positions
    blocks = page.get_text("dict")
    
    question_positions = []
    
    for block in blocks["blocks"]:
        if "lines" in block:
            for line in block["lines"]:
                for span in line["spans"]:
                    text = span["text"].strip()
                    # Look for question numbers like "27.", "28.", etc.
                    if re.match(r'^\d+\.$', text):
                        x = span["bbox"][0]
                        y = span["bbox"][1]
                        question_num = text.replace('.', '')
                        question_positions.append((question_num, x, y))
                        print(f"Question {question_num}: X={x:.1f}, Y={y:.1f}")
    
    doc.close()
    return question_positions

if __name__ == "__main__":
    find_question_numbers()