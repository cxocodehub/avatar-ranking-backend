from fastapi import APIRouter
from pymongo import MongoClient
from typing import Dict, List

router = APIRouter()

def get_db_connection():
    client = MongoClient('mongodb://localhost:27017/')
    return client['avatar_ranking']['questions']

@router.get("/statistics/overview")
async def get_statistics_overview():
    """Get complete question database statistics"""
    collection = get_db_connection()
    
    total_questions = collection.count_documents({})
    
    # Topic distribution
    topic_pipeline = [
        {"$group": {"_id": "$topic", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    topic_stats = list(collection.aggregate(topic_pipeline))
    
    # Difficulty distribution
    difficulty_pipeline = [
        {"$group": {"_id": "$difficulty", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    difficulty_stats = list(collection.aggregate(difficulty_pipeline))
    
    # Language distribution
    language_pipeline = [
        {"$group": {"_id": "$language", "count": {"$sum": 1}}}
    ]
    language_stats = list(collection.aggregate(language_pipeline))
    
    return {
        "total_questions": total_questions,
        "topics": {item["_id"]: item["count"] for item in topic_stats},
        "difficulty": {item["_id"]: item["count"] for item in difficulty_stats},
        "languages": {item["_id"]: item["count"] for item in language_stats},
        "exam_info": {
            "subject": "Mathematics",
            "exam_type": "JEE",
            "year": 2025
        }
    }

@router.get("/statistics/topics")
async def get_topic_statistics():
    """Get detailed topic-wise statistics"""
    collection = get_db_connection()
    
    pipeline = [
        {
            "$group": {
                "_id": "$topic",
                "count": {"$sum": 1},
                "easy": {"$sum": {"$cond": [{"$eq": ["$difficulty", "easy"]}, 1, 0]}},
                "medium": {"$sum": {"$cond": [{"$eq": ["$difficulty", "medium"]}, 1, 0]}},
                "hard": {"$sum": {"$cond": [{"$eq": ["$difficulty", "hard"]}, 1, 0]}},
                "avg_word_count": {"$avg": "$word_count"}
            }
        },
        {"$sort": {"count": -1}}
    ]
    
    return list(collection.aggregate(pipeline))

@router.get("/statistics/questions/{topic}")
async def get_questions_by_topic(topic: str):
    """Get all questions for a specific topic"""
    collection = get_db_connection()
    
    questions = list(collection.find(
        {"topic": topic},
        {"question_number": 1, "difficulty": 1, "word_count": 1, "text_content": 1}
    ).sort("question_number", 1))
    
    return {
        "topic": topic,
        "count": len(questions),
        "questions": questions
    }