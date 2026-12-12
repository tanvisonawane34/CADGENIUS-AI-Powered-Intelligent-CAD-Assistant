from fastapi import FastAPI, HTTPException, UploadFile, File
from pathlib import Path
import sys
import os
import uuid

# Add backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from autocad.autocad_connector import open_autocad

app = FastAPI(
    
    title="CADGENIUS",
    description="AI-Powered Intelligent CAD Assistant",
    version="1.0.0"
)

# CAD file upload directory
UPLOAD_DIR = Path(__file__).parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Allowed CAD file formats
ALLOWED_EXTENSIONS = {".dwg", ".dxf"}

@app.get("/")
async def home():
    return {
        "message": "Welcome to CADGENIUS!",
        "status": "Backend is running successfully"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy"
    }

@app.post("/autocad/open")
async def launch_autocad():
    try:
        result = open_autocad()
        if result != "AutoCAD launched successfully!":
            raise HTTPException(status_code=500, detail=result)

        return {
            "message": result,
            "status": "success"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@app.post("/upload")
async def upload_cad_file(file: UploadFile = File(...)):

    # Check file extension
    file_extension = Path(file.filename or "").suffix.lower()

    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only DWG and DXF files are allowed."
        )

    # Generate a unique filename
    safe_filename = f"{uuid.uuid4().hex}{file_extension}"

    file_path = UPLOAD_DIR / safe_filename

    try:
        # Save uploaded file
        with open(file_path, "wb") as buffer:
            while chunk := await file.read(1024 * 1024):
                buffer.write(chunk)

        return {
            "message": "CAD file uploaded successfully!",
            "filename": safe_filename,
            "status": "success"
        }

    except Exception as e:
        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        await file.close()