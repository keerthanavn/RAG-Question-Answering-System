import os
import shutil
import uuid
from typing import Annotated

from fastapi import APIRouter, UploadFile, File, HTTPException
from app.schemas.pdf_schemas import QuestionRequest

from app.rag import process_pdf, ask_question


router = APIRouter()

DOCUMENTS_FOLDER = "./documents"

os.makedirs(DOCUMENTS_FOLDER, exist_ok=True)

@router.post("/upload")
async def upload_pdf(
    file: Annotated[UploadFile, File(...)]
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail=f"{file.filename} is not a PDF"
        )

    safe_filename = os.path.basename(file.filename)

    stored_name = f"{uuid.uuid4()}_{safe_filename}"

    file_path = os.path.join(
        DOCUMENTS_FOLDER,
        stored_name
    )

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        chunk_count = process_pdf(
            file_path,
            safe_filename
        )

        return {
            "message": "PDF processing completed",
            "filename": safe_filename,
            "chunks": chunk_count
        }

    except Exception as error:
        if os.path.exists(file_path):
            os.remove(file_path)

        raise HTTPException(
            status_code=500,
            detail=f"Could not process {safe_filename}: {str(error)}"
        )

    finally:
        await file.close()
        return {
        "message": "PDF processing completed",
        "files": file.filename
    }


@router.post("/ask")
def ask(request: QuestionRequest):

    try:
        return ask_question(request.question)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )