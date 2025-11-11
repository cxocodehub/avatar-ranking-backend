import fitz
import os
import re
from pymongo import MongoClient
from datetime import datetime
import base64

def extract_question_data(pdf_path):
    """Extract question data from PDF"""
    try:
        doc = fitz.open(pdf_path)
        page = doc.load_page(0)
        
        # Extract text
        text = page.get_text()
        
        # Extract images as base64
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
        img_data = pix.tobytes("png")
        img_base64 = base64.b64encode(img_data).decode('utf-8')
        
        doc.close()
        
        # Parse question number
        q_match = re.search(r'^(\d+)\.', text.strip())
        question_number = int(q_match.group(1)) if q_match else None
        
        # Check for options
        options = []
        for option in ['(A)', '(B)', '(C)', '(D)']:
            if option in text:
                # Extract option text
                pattern = rf'{re.escape(option)}\s*([^(]*?)(?=\([A-D]\)|$)'
                match = re.search(pattern, text, re.DOTALL)
                if match:
                    options.append({
                        'label': option.strip('()'),
                        'text': match.group(1).strip()
                    })
        
        # Determine language
        hindi_chars = len(re.findall(r'[\u0900-\u097F]', text))
        language = 'bilingual' if hindi_chars > 10 else 'english'
        
        return {
            'question_number': question_number,
            'text_content': text.strip(),
            'image_base64': img_base64,
            'options': options,
            'language': language,
            'word_count': len(text.split()),
            'has_mathematical_content': bool(re.search(r'[∫∑∆√π∞≤≥±×÷]|sin|cos|tan|log|dx|dy', text)),
            'extracted_at': datetime.now()
        }
    except Exception as e:
        return {'error': str(e)}

def store_questions_in_db():
    """Store all questions in MongoDB"""
    
    # Connect to MongoDB
    client = MongoClient('mongodb://localhost:27017/')
    db = client['avatar_ranking']
    collection = db['questions']
    
    # Clear existing questions
    collection.delete_many({})
    print("Cleared existing questions from database")
    
    # Find all question files
    question_files = []
    for file in os.listdir('question_images'):
        if file.startswith('page_') and file.endswith('.pdf') and '_q_' in file:
            question_files.append(file)
    
    question_files.sort()
    
    # Group by question number to avoid duplicates
    questions_by_number = {}
    
    for file in question_files:
        match = re.search(r'_q_(\d+)\.pdf', file)
        if match:
            q_num = int(match.group(1))
            if q_num not in questions_by_number:
                questions_by_number[q_num] = []
            questions_by_number[q_num].append(file)
    
    stored_count = 0
    
    for q_num in sorted(questions_by_number.keys()):
        files = questions_by_number[q_num]
        
        # Use English version if available, otherwise use first file
        english_file = None
        for file in files:
            if 'page_3_' in file or 'page_5_' in file or 'page_7_' in file:  # English pages
                english_file = file
                break
        
        selected_file = english_file if english_file else files[0]
        file_path = f"question_images/{selected_file}"
        
        print(f"Processing Question {q_num}: {selected_file}")
        
        # Extract question data
        question_data = extract_question_data(file_path)
        
        if 'error' not in question_data:
            # Add metadata
            question_data.update({
                'source_file': selected_file,
                'subject': 'Mathematics',
                'exam_type': 'JEE',
                'year': 2025,
                'difficulty': 'medium',  # Default
                'topic': 'unknown',  # To be classified later
                'status': 'active'
            })
            
            # Insert into database
            result = collection.insert_one(question_data)
            stored_count += 1
            print(f"  OK Stored with ID: {result.inserted_id}")
        else:
            print(f"  ERROR: {question_data['error']}")
    
    print(f"\n=== DATABASE STORAGE SUMMARY ===")
    print(f"Questions stored: {stored_count}")
    print(f"Total documents in collection: {collection.count_documents({})}")
    
    # Show sample question
    sample = collection.find_one()
    if sample:
        print(f"\nSample question:")
        print(f"  Number: {sample.get('question_number')}")
        print(f"  Language: {sample.get('language')}")
        print(f"  Options: {len(sample.get('options', []))}")
        print(f"  Word count: {sample.get('word_count')}")
    
    client.close()

if __name__ == "__main__":
    store_questions_in_db()