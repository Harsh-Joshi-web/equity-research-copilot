
import logging

from pathlib import Path
from threading import Lock
from uuid import uuid4

from fastapi import (
    FastAPI,
    File,
    Form,
    HTTPException,
    UploadFile
)

from fastapi.middleware.cors import CORSMiddleware

from document_loader import extract_pdf_text
from chunker import create_chunks
from embeddings import generate_embeddings

from vector_store import (
    add_to_vector_store,
    load_vector_store
)


app = FastAPI(
    title="Equity Research Copilot API"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


UPLOAD_DIR = (
    Path(__file__).resolve().parent
    / "data"
    / "uploads"
)

MAX_FILE_SIZE = 20 * 1024 * 1024

INGESTION_LOCK = Lock()

logger = logging.getLogger(__name__)


@app.get("/health")
def health_check():

    return {"status": "ok"}


@app.post("/reports", status_code=201)
def upload_report(
    file: UploadFile = File(...),
    company: str = Form(...),
    fiscal_year: int = Form(...)
):

    document_id = str(uuid4())

    file_path = UPLOAD_DIR / f"{document_id}.pdf"

    indexing_started = False

    try:

        # Step 1: Validate report information
        company = company.strip()

        if not company:
            raise HTTPException(
                status_code=400,
                detail="Company name is required"
            )

        if not 1900 <= fiscal_year <= 2100:
            raise HTTPException(
                status_code=400,
                detail="Invalid fiscal year"
            )

        if (
            not file.filename
            or not file.filename.lower().endswith(".pdf")
        ):
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are allowed"
            )

        if file.content_type != "application/pdf":
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF content type"
            )

        # Step 2: Validate file contents
        contents = file.file.read(MAX_FILE_SIZE + 1)

        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="PDF exceeds the 20 MB size limit"
            )

        if not contents.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file"
            )

        # Prevent concurrent ingestion operations
        with INGESTION_LOCK:

            # Step 3: Save uploaded PDF
            UPLOAD_DIR.mkdir(
                parents=True,
                exist_ok=True
            )

            file_path.write_bytes(contents)

            # Step 4: Extract PDF text
            pages = extract_pdf_text(file_path)

            extracted_pages = len(pages)

            total_characters = sum(
                len(page["text"])
                for page in pages
            )

            # Step 5: Generate chunks
            chunks = create_chunks(
                pages=pages,
                document_id=document_id,
                company=company,
                fiscal_year=fiscal_year,
                filename=file.filename
            )

            if not chunks:
                raise ValueError(
                    "No valid chunks generated"
                )

            total_chunks = len(chunks)

            # Step 6: Generate embeddings
            texts = [
                chunk["text"]
                for chunk in chunks
            ]

            embeddings = generate_embeddings(texts)

            # Step 7: Update persistent vector store
            indexing_started = True

            index, all_chunks = add_to_vector_store(
                embeddings=embeddings,
                new_chunks=chunks
            )

            total_indexed_vectors = index.ntotal

        # Step 8: Return successful response
        return {
            "document_id": document_id,
            "filename": file.filename,
            "company": company,
            "fiscal_year": fiscal_year,
            "status": "indexed",
            "extracted_pages": extracted_pages,
            "total_characters": total_characters,
            "total_chunks": total_chunks,
            "embedding_dimension": embeddings.shape[1],
            "total_indexed_vectors": total_indexed_vectors,
            "message": (
                "PDF uploaded and indexed successfully"
            )
        }

    except HTTPException:
        raise

    except ValueError as error:

        if not indexing_started:

            file_path.unlink(missing_ok=True)

            raise HTTPException(
                status_code=422,
                detail=str(error)
            ) from error

        logger.exception("Vector indexing failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to update the vector store"
        ) from error

    except Exception as error:

        if not indexing_started:
            file_path.unlink(missing_ok=True)

        logger.exception("Report ingestion failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to process uploaded PDF"
        ) from error

    finally:
        file.file.close()


@app.get("/reports")
def get_reports():

    try:

        with INGESTION_LOCK:

            index, chunks = load_vector_store()

        if index is None:
            return {
                "total_reports": 0,
                "total_indexed_vectors": 0,
                "reports": []
            }

        documents = {}

        for chunk in chunks:

            document_id = chunk["document_id"]

            if document_id not in documents:

                documents[document_id] = {
                    "document_id": document_id,
                    "filename": chunk["filename"],
                    "company": chunk["company"],
                    "fiscal_year": chunk["fiscal_year"],
                    "status": "indexed",
                    "total_chunks": 0
                }

            documents[document_id]["total_chunks"] += 1

        reports = list(documents.values())

        return {
            "total_reports": len(reports),
            "total_indexed_vectors": index.ntotal,
            "reports": reports
        }

    except Exception as error:

        logger.exception("Unable to load reports")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve indexed reports"
        ) from error
