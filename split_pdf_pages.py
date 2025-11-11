import fitz  # PyMuPDF
import os

def split_pdf_into_pages():
    """Split the main PDF into individual page PDFs"""
    
    # Create output directory
    output_dir = "question_images"
    os.makedirs(output_dir, exist_ok=True)
    
    # Open the main PDF
    pdf_path = "pdfs/test2024.pdf"
    doc = fitz.open(pdf_path)
    
    print(f"PDF has {len(doc)} pages")
    print("Splitting into individual page PDFs...")
    
    for page_num in range(len(doc)):
        # Create a new PDF with just this page
        new_doc = fitz.open()
        new_doc.insert_pdf(doc, from_page=page_num, to_page=page_num)
        
        # Save as individual PDF
        page_pdf_path = f"{output_dir}/page_{page_num + 1}.pdf"
        new_doc.save(page_pdf_path)
        new_doc.close()
        
        print(f"Created: {page_pdf_path}")
    
    doc.close()
    print(f"\nSuccessfully created {len(doc)} individual page PDFs")

if __name__ == "__main__":
    split_pdf_into_pages()