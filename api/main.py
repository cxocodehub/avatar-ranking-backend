from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pymongo import MongoClient
from pdf_processor import PDFProcessor
from statistics import router as stats_router
from test_routes import router as test_router
from image_routes import router as image_router
import os
import shutil

app = FastAPI(title="Avatar Ranking API")
pdf_processor = PDFProcessor()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(stats_router, prefix="/api", tags=["statistics"])
app.include_router(test_router, prefix="/api", tags=["tests"])
app.include_router(image_router, prefix="/api", tags=["images"])

# Serve static images
app.mount("/images", StaticFiles(directory="../extracted_images"), name="images")

# MongoDB connection
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017/avatar_ranking")
client = MongoClient(MONGODB_URL)
db = client.avatar_ranking

@app.get("/")
async def root():
    return {"message": "Avatar Ranking API"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    # Save uploaded file
    file_path = f"/app/uploads/{file.filename}"
    os.makedirs("/app/uploads", exist_ok=True)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Process PDF
    questions = pdf_processor.process_pdf(file_path)
    
    # Store in database
    for question in questions:
        db.questions.insert_one(question)
    
    return {
        "filename": file.filename, 
        "status": "processed",
        "questions_extracted": len(questions)
    }

@app.get("/questions")
async def get_questions():
    questions = list(db.questions.find({}, {"_id": 0}))
    return {"questions": questions}

@app.get("/question-image/{question_id}")
async def get_question_image(question_id: int):
    from fastapi.responses import FileResponse
    question = db.questions.find_one({"question_id": question_id})
    if question and "image_path" in question:
        return FileResponse(question["image_path"])
    return {"error": "Question image not found"}