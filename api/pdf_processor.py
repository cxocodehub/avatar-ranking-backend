import fitz  # PyMuPDF
from PIL import Image
import io
from typing import List, Dict
import os

class PDFProcessor:
    def __init__(self):
        self.output_dir = "/app/question_images"
        os.makedirs(self.output_dir, exist_ok=True)
    
    def pdf_to_images(self, pdf_path: str) -> List[str]:
        """Convert PDF pages to images"""
        doc = fitz.open(pdf_path)
        image_paths = []
        
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom for better quality
            
            img_path = f"{self.output_dir}/page_{page_num + 1}.png"
            pix.save(img_path)
            image_paths.append(img_path)
        
        doc.close()
        return image_paths
    
    def detect_question_boundaries(self, page_image_path: str) -> List[tuple]:
        """Detect question boundaries on a page - returns list of (y_start, y_end) coordinates"""
        # Placeholder: For now, assume 2 questions per page
        # Later: implement ML-based question boundary detection
        img = Image.open(page_image_path)
        height = img.height
        
        # Simple split: divide page into equal parts based on typical question count
        questions_per_page = 2
        question_height = height // questions_per_page
        
        boundaries = []
        for i in range(questions_per_page):
            y_start = i * question_height
            y_end = (i + 1) * question_height
            boundaries.append((y_start, y_end))
        
        return boundaries
    
    def crop_question_images(self, page_image_path: str, boundaries: List[tuple], page_num: int) -> List[str]:
        """Crop individual questions from page image"""
        img = Image.open(page_image_path)
        question_images = []
        
        for idx, (y_start, y_end) in enumerate(boundaries):
            # Crop question region
            question_img = img.crop((0, y_start, img.width, y_end))
            
            # Save cropped question
            question_path = f"{self.output_dir}/question_p{page_num}_q{idx+1}.png"
            question_img.save(question_path)
            question_images.append(question_path)
        
        return question_images
    
    def extract_question_regions(self, image_paths: List[str]) -> List[Dict]:
        """Extract individual question regions from page images"""
        questions = []
        question_id = 1
        
        for page_idx, page_img_path in enumerate(image_paths):
            # Detect question boundaries on this page
            boundaries = self.detect_question_boundaries(page_img_path)
            
            # Crop individual questions
            question_img_paths = self.crop_question_images(page_img_path, boundaries, page_idx + 1)
            
            # Create question records
            for q_idx, q_img_path in enumerate(question_img_paths):
                questions.append({
                    'question_id': question_id,
                    'question_number': question_id,
                    'image_path': q_img_path,
                    'page_number': page_idx + 1,
                    'question_on_page': q_idx + 1,
                    'subject': 'Mathematics',
                    'difficulty': 'Medium',
                    'marks': 1
                })
                question_id += 1
        
        return questions
    
    def process_pdf(self, pdf_path: str) -> List[Dict]:
        """Main processing function - converts PDF to question images"""
        # Convert PDF to images
        image_paths = self.pdf_to_images(pdf_path)
        
        # Extract question regions
        questions = self.extract_question_regions(image_paths)
        
        # Add metadata
        filename = os.path.basename(pdf_path)
        for question in questions:
            question['source_file'] = filename
            question['pdf_path'] = pdf_path
        
        return questions