from PIL import Image
import pytesseract

def verify_page3_content():
    """Verify if page 3 contains question numbers 1. and 2."""
    
    page_path = "question_images/page_3.png"
    
    try:
        img = Image.open(page_path)
        print(f"Page 3 image size: {img.width} x {img.height}")
        
        # Try OCR to find text
        try:
            # Get all text from the page
            text = pytesseract.image_to_string(img)
            print("\n=== OCR Text from Page 3 ===")
            print(text[:500])  # First 500 characters
            
            # Check for question patterns
            if "1." in text:
                print("\n✅ Found '1.' in page 3")
            else:
                print("\n❌ '1.' not found in page 3")
                
            if "2." in text:
                print("✅ Found '2.' in page 3")
            else:
                print("❌ '2.' not found in page 3")
                
            # Get detailed OCR data
            ocr_data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
            
            print("\n=== Question Number Positions ===")
            for i, text_item in enumerate(ocr_data['text']):
                if text_item.strip() in ['1.', '2.', '1', '2']:
                    x = ocr_data['left'][i]
                    y = ocr_data['top'][i]
                    w = ocr_data['width'][i]
                    h = ocr_data['height'][i]
                    print(f"Found '{text_item}' at position x={x}, y={y}, size={w}x{h}")
                    
        except Exception as e:
            print(f"OCR failed: {e}")
            print("Manual inspection needed - OCR not available")
            
    except Exception as e:
        print(f"Error opening page 3: {e}")

if __name__ == "__main__":
    verify_page3_content()