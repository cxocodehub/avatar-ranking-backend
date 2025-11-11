from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pymongo import MongoClient
import base64

router = APIRouter()

def get_db():
    client = MongoClient('mongodb://localhost:27017/')
    return client['avatar_ranking']

@router.get("/question/{question_number}/image")
async def get_question_image(question_number: int):
    """Get question image as PNG"""
    db = get_db()
    
    question = db.questions.find_one(
        {"question_number": question_number},
        {"image_base64": 1}
    )
    
    if not question or not question.get("image_base64"):
        raise HTTPException(status_code=404, detail="Question image not found")
    
    # Decode base64 to binary
    image_data = base64.b64decode(question["image_base64"])
    
    return Response(content=image_data, media_type="image/png")

@router.get("/question/{question_number}")
async def get_question_data(question_number: int):
    """Get complete question data"""
    db = get_db()
    
    question = db.questions.find_one(
        {"question_number": question_number},
        {"_id": 0}
    )
    
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    return question