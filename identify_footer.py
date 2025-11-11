import fitz
import re

def identify_footer_patterns():
    pdf_path = "question_images/page_4.pdf"
    
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)
    
    # Get all text blocks with positions
    blocks = page.get_text("dict")
    
    # Look for footer patterns in bottom 20% of page
    page_height = page.rect.height
    footer_area_start = page_height * 0.8
    
    footer_texts = []
    
    for block in blocks["blocks"]:
        if "lines" in block:
            for line in block["lines"]:
                line_y = line["bbox"][1]  # Y position of line
                
                if line_y > footer_area_start:  # In footer area
                    line_text = ""
                    for span in line["spans"]:
                        line_text += span["text"]
                    
                    line_text = line_text.strip()
                    if line_text:
                        footer_texts.append((line_text, line_y))
                        print(f"Footer text at Y={line_y}: '{line_text}'")
    
    # Common footer patterns to look for
    footer_patterns = [
        r'page \d+ of \d+',
        r'\d+/\d+',
        r'©.*',
        r'www\.',
        r'\.com',
        r'all rights reserved',
        r'confidential'
    ]
    
    print("\nIdentified footer patterns:")
    for text, y_pos in footer_texts:
        for pattern in footer_patterns:
            if re.search(pattern, text.lower()):
                print(f"  FOOTER MATCH: '{text}' at Y={y_pos}")
                break
    
    doc.close()
    return footer_texts

if __name__ == "__main__":
    identify_footer_patterns()