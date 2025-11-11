from fastapi import APIRouter, HTTPException
from pymongo import MongoClient
from models import TestSession, TestSubmission, User
from datetime import datetime, timedelta
import random
from bson import ObjectId

router = APIRouter()

def get_db():
    client = MongoClient('mongodb://localhost:27017/')
    return client['avatar_ranking']

@router.post("/users")
async def create_user(user: User):
    """Create a new user"""
    db = get_db()
    
    # Check if user exists
    if db.users.find_one({"email": user.email}):
        raise HTTPException(status_code=400, detail="User already exists")
    
    user_doc = user.dict()
    user_doc["created_at"] = datetime.now()
    
    result = db.users.insert_one(user_doc)
    return {"user_id": str(result.inserted_id), "message": "User created"}

@router.post("/test/start")
async def start_test(user_email: str, topic: str = None, difficulty: str = None):
    """Start a new test session"""
    db = get_db()
    
    # Find user
    user = db.users.find_one({"email": user_email})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get questions based on filters
    query = {}
    if topic and topic != "all":
        query["topic"] = topic
    if difficulty and difficulty != "all":
        query["difficulty"] = difficulty
    
    questions = list(db.questions.find(query, {"question_number": 1}))
    
    if not questions:
        raise HTTPException(status_code=404, detail="No questions found")
    
    # Randomize and limit to 10 questions
    random.shuffle(questions)
    selected_questions = [q["question_number"] for q in questions[:10]]
    
    # Create test session
    session = {
        "user_id": str(user["_id"]),
        "user_email": user_email,
        "questions": selected_questions,
        "start_time": datetime.now(),
        "duration_minutes": 30,  # 30 minutes for 10 questions
        "status": "active"
    }
    
    result = db.test_sessions.insert_one(session)
    
    return {
        "session_id": str(result.inserted_id),
        "questions": selected_questions,
        "duration_minutes": 30,
        "start_time": session["start_time"]
    }

@router.get("/test/{session_id}/question/{question_number}")
async def get_question(session_id: str, question_number: int):
    """Get a specific question for the test session"""
    db = get_db()
    
    # Verify session
    session = db.test_sessions.find_one({"_id": ObjectId(session_id)})
    if not session or question_number not in session["questions"]:
        raise HTTPException(status_code=404, detail="Question not found in session")
    
    # Get question with image
    question = db.questions.find_one(
        {"question_number": question_number},
        {"_id": 0}  # Include image data
    )
    
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    return question

@router.post("/test/{session_id}/submit")
async def submit_test(session_id: str, submission: TestSubmission):
    """Submit test answers"""
    db = get_db()
    
    # Verify session
    session = db.test_sessions.find_one({"_id": ObjectId(session_id)})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Calculate score (simplified - assuming correct answers are stored)
    total_questions = len(session["questions"])
    score = 0  # Will implement proper scoring later
    
    # Store submission
    submission_doc = {
        "session_id": session_id,
        "user_id": session["user_id"],
        "answers": [answer.dict() for answer in submission.answers],
        "submit_time": datetime.now(),
        "score": score,
        "total_questions": total_questions
    }
    
    result = db.submissions.insert_one(submission_doc)
    
    # Update session status
    db.test_sessions.update_one(
        {"_id": ObjectId(session_id)},
        {"$set": {"status": "completed", "completed_at": datetime.now()}}
    )
    
    return {
        "submission_id": str(result.inserted_id),
        "score": score,
        "total_questions": total_questions,
        "message": "Test submitted successfully"
    }

@router.get("/user/{user_email}/results")
async def get_user_results(user_email: str):
    """Get all test results for a user"""
    db = get_db()
    
    user = db.users.find_one({"email": user_email})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get all submissions for user
    submissions = list(db.submissions.find(
        {"user_id": str(user["_id"])},
        {"_id": 0, "answers": 0}  # Exclude detailed answers
    ).sort("submit_time", -1))
    
    return {
        "user_email": user_email,
        "total_tests": len(submissions),
        "results": submissions
    }