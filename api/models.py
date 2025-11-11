from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class User(BaseModel):
    username: str
    email: str
    full_name: str

class TestSession(BaseModel):
    user_id: str
    questions: List[int]  # question numbers
    start_time: datetime
    duration_minutes: int = 180  # 3 hours default

class Answer(BaseModel):
    question_number: int
    selected_option: str  # A, B, C, D
    time_taken: int  # seconds

class TestSubmission(BaseModel):
    session_id: str
    answers: List[Answer]
    submit_time: datetime