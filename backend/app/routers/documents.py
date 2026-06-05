from io import BytesIO
from pathlib import Path
from uuid import uuid4

from docx import Document as DocxDocument
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.concurrency import run_in_threadpool
from PyPDF2 import PdfReader

from app.database import execute, fetch_all
from app.models.schemas import UserResponse
from app.routers.auth import me

router = APIRouter(tags=["documents"])
DUMMY_FILE_URL = "https://supabase.storage/dummy"


def _extract_text_from_upload(filename: str, content: bytes) -> str:
    suffix = Path(filename).suffix.lower()

    if suffix == ".txt":
        try:
            return content.decode("utf-8")
        except UnicodeDecodeError:
            return content.decode("latin-1", errors="ignore")

    if suffix == ".pdf":
        reader = PdfReader(BytesIO(content))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages).strip()

    if suffix == ".docx":
        document = DocxDocument(BytesIO(content))
        paragraphs = [paragraph.text for paragraph in document.paragraphs if paragraph.text]
        return "\n".join(paragraphs).strip()

    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Unsupported file type. Only .txt, .pdf, and .docx are allowed.",
    )


def _build_document_rows(documents):
    return [dict(document) for document in documents]


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    current_user: UserResponse = Depends(me),
):
    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="A file name is required.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty.")

    extracted_text = await run_in_threadpool(_extract_text_from_upload, file.filename, content)
    word_count = len(extracted_text.split()) if extracted_text else 0
    document_id = uuid4()

    await execute(
        """
        INSERT INTO documents (id, user_id, filename, file_url, content_text, word_count)
        VALUES ($1, $2, $3, $4, $5, $6)
        """,
        document_id,
        current_user.id,
        file.filename,
        DUMMY_FILE_URL,
        extracted_text,
        word_count,
    )

    return {"document_id": document_id}


@router.get("/")
async def list_documents(current_user: UserResponse = Depends(me)):
    documents = await fetch_all(
        """
        SELECT id, user_id, filename, file_url, content_text, word_count, created_at
        FROM documents
        WHERE user_id = $1
        ORDER BY created_at DESC
        """,
        current_user.id,
    )
    return _build_document_rows(documents)
