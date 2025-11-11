from pymongo import MongoClient
import base64
import os

def extract_images():
    """Extract images from database and save as PNG files"""
    client = MongoClient('mongodb://localhost:27017/')
    db = client['avatar_ranking']
    
    # Create output directory
    output_dir = "extracted_images"
    os.makedirs(output_dir, exist_ok=True)
    
    # Get all questions with images
    questions = db.questions.find({}, {"question_number": 1, "image_base64": 1})
    
    for question in questions:
        q_num = question["question_number"]
        image_data = question["image_base64"]
        
        if image_data:
            # Decode base64 to binary
            binary_data = base64.b64decode(image_data)
            
            # Save as PNG file
            filename = f"question_{q_num}.png"
            filepath = os.path.join(output_dir, filename)
            
            with open(filepath, "wb") as f:
                f.write(binary_data)
            
            print(f"Saved: {filename} ({len(binary_data)} bytes)")
    
    client.close()
    print(f"\nImages saved to: {output_dir}/")

def extract_single_image(question_number):
    """Extract single image by question number"""
    client = MongoClient('mongodb://localhost:27017/')
    db = client['avatar_ranking']
    
    question = db.questions.find_one(
        {"question_number": question_number}, 
        {"image_base64": 1}
    )
    
    if question and question.get("image_base64"):
        binary_data = base64.b64decode(question["image_base64"])
        filename = f"question_{question_number}.png"
        
        with open(filename, "wb") as f:
            f.write(binary_data)
        
        print(f"Saved: {filename} ({len(binary_data)} bytes)")
        return filename
    else:
        print(f"Question {question_number} not found or has no image")
        return None
    
    client.close()

if __name__ == "__main__":
    # Extract all images
    extract_images()
    
    # Or extract single image
    # extract_single_image(7)