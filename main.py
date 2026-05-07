from fastapi import (
    FastAPI,
    Request,
    UploadFile,
    File,
    Form,
    BackgroundTasks
)

from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import shutil
import os

from database import (
    SessionLocal,
    UploadedPDF
)
from sqlalchemy import desc
import json

from english_extract import run_extraction as run_english_extraction
from kannada_extract import run_extraction as run_kannada_extraction

# -----------------------------------
# CREATE APP
# -----------------------------------

app = FastAPI()

# -----------------------------------
# GLOBAL STATE FOR PROGRESS TRACKING
# -----------------------------------
EXTRACTION_STATUS = {}

# -----------------------------------
# CREATE DIRECTORIES
# -----------------------------------
os.makedirs("uploads", exist_ok=True)
os.makedirs("output", exist_ok=True)

# -----------------------------------
# STATIC FILES
# -----------------------------------

app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)

app.mount(
    "/output",
    StaticFiles(directory="output"),
    name="output"
)

# -----------------------------------
# TEMPLATES
# -----------------------------------

templates = Jinja2Templates(
    directory="templates"
)

# -----------------------------------
# HOME PAGE
# -----------------------------------

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )

# -----------------------------------
# PDF UPLOAD ROUTE
# -----------------------------------

@app.post("/upload")
async def upload_pdf(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    language: str = Form(...)
):

    # Only PDF allowed
    if file.content_type != "application/pdf":
        return {
            "message": "Only PDF files are allowed"
        }

    # Save PDF with language prefix
    new_filename = f"{language}_{file.filename}"
    file_path = f"uploads/{new_filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Store in database
    db = SessionLocal()

    pdf_data = UploadedPDF(
        filename=new_filename,
        language=language,
        filepath=file_path
    )

    db.add(pdf_data)

    db.commit()

    db.close()

    # Initialize progress state
    EXTRACTION_STATUS[new_filename] = {"status": "starting", "current_page": 0, "total_pages": 0}

    # Trigger extraction in background
    output_base_dir = f"output/{new_filename}"
    if language.lower() == "english":
        background_tasks.add_task(run_english_extraction, file_path, output_base_dir, EXTRACTION_STATUS, new_filename)
    elif language.lower() == "kannada":
        background_tasks.add_task(run_kannada_extraction, file_path, output_base_dir, EXTRACTION_STATUS, new_filename)

    return {
        "success": True,
        "filename": new_filename,
        "message": f"{language.upper()} PDF uploaded successfully"
    }

# -----------------------------------
# PROGRESS ENDPOINT
# -----------------------------------
@app.get("/progress/{filename}")
async def get_progress(filename: str):
    progress = EXTRACTION_STATUS.get(filename)
    if not progress:
        return {"status": "unknown"}
    return progress

# -----------------------------------
# RECENT EXTRACTIONS ENDPOINT
# -----------------------------------
@app.get("/api/recent-extractions")
async def get_recent_extractions():
    db = SessionLocal()
    # Fetch top 5 recent PDFs that have extraction data
    recent = db.query(UploadedPDF).filter(UploadedPDF.extraction_data != None).order_by(desc(UploadedPDF.id)).limit(5).all()
    
    results = []
    for pdf in recent:
        try:
            data = json.loads(pdf.extraction_data)
            results.append({
                "filename": pdf.filename,
                "language": pdf.language,
                "extraction_data": data
            })
        except Exception:
            continue
            
    db.close()
    return {"extractions": results}