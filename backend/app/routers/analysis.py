from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import Response

from app.database import execute, fetch_all, fetch_one
from app.models.schemas import AnalysisResult, PlagiarismSource, UserResponse
from app.routers.auth import me
from app.services.ai_detector import detect_ai_content
from app.services.plagiarism import check_plagiarism
from app.services.readability import calculate_readability
from app.services.report_gen import generate_pdf_report

router = APIRouter(tags=["analysis"])


def _build_analysis_result(report_row, source_rows) -> AnalysisResult:
    report = dict(report_row)
    ai_score = float(report.get("ai_score", 0.0) or 0.0)
    plagiarism_score = float(report.get("plagiarism_score", 0.0) or 0.0)
    overall_score = max(ai_score, plagiarism_score)
    if overall_score > 0.50:
        verdict = "High Risk"
    elif overall_score > 0.25:
        verdict = "Moderate Risk"
    else:
        verdict = "Clear"

    sources = []
    for source_row in source_rows:
        source = dict(source_row)
        sources.append(
            PlagiarismSource(
                id=source["id"],
                analysis_id=source["report_id"],
                source_url=source["source_url"],
                matched_text=source.get("matched_text"),
                similarity_score=float(source.get("similarity", 0.0) or 0.0),
                created_at=source.get("created_at"),
            )
        )

    return AnalysisResult(
        id=report["id"],
        user_id=report["user_id"],
        document_id=report["document_id"],
        document_text=report.get("document_text"),
        ai_score=ai_score,
        human_score=float(report.get("human_score", 0.0) or 0.0),
        grade_level=report.get("grade_level"),
        plagiarism_score=plagiarism_score,
        readability_score=report.get("readability_score"),
        overall_score=overall_score,
        verdict=verdict,
        status=report.get("status", "completed"),
        summary=report.get("summary"),
        sources=sources,
        created_at=report.get("created_at"),
        updated_at=report.get("updated_at"),
    )


async def _fetch_sources_for_report(report_id: UUID):
    return await fetch_all(
        """
        SELECT id, report_id, source_url, similarity, matched_text, created_at
        FROM plagiarism_sources
        WHERE report_id = $1
        ORDER BY created_at DESC
        """,
        report_id,
    )


async def _fetch_report_for_document(doc_id: UUID, user_id: UUID):
    report_row = await fetch_one(
        """
        SELECT
            r.id,
            d.user_id,
            r.document_id,
            d.content_text AS document_text,
            r.ai_score,
            r.human_score,
            r.grade_level,
            r.plagiarism_score,
            r.readability_score,
            r.status,
            r.created_at
        FROM reports r
        JOIN documents d ON d.id = r.document_id
        WHERE r.document_id = $1 AND d.user_id = $2
        ORDER BY r.created_at DESC
        LIMIT 1
        """,
        doc_id,
        user_id,
    )
    if report_row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")
    return report_row


@router.post("/analyse/{doc_id}", response_model=AnalysisResult)
async def analyse_document(doc_id: UUID, current_user: UserResponse = Depends(me)) -> AnalysisResult:
    document = await fetch_one(
        """
        SELECT id, user_id, content_text
        FROM documents
        WHERE id = $1 AND user_id = $2
        """,
        doc_id,
        current_user.id,
    )
    if document is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")

    existing_report = await fetch_one(
        """
        SELECT id
        FROM reports
        WHERE document_id = $1
        LIMIT 1
        """,
        doc_id,
    )
    if existing_report is not None:
        report_row = await _fetch_report_for_document(doc_id, current_user.id)
        source_rows = await _fetch_sources_for_report(report_row["id"])
        return _build_analysis_result(report_row, source_rows)

    document_text = document["content_text"] or ""
    ai_result = await detect_ai_content(document_text)
    plagiarism_result = await run_in_threadpool(check_plagiarism, document_text)
    readability_result = await run_in_threadpool(calculate_readability, document_text)

    report_id = uuid4()
    await execute(
        """
        INSERT INTO reports (
            id,
            document_id,
            ai_score,
            human_score,
            plagiarism_score,
            readability_score,
            grade_level,
            status
        )
        VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
        """,
        report_id,
        doc_id,
        ai_result.get("Fake", 0.0),
        ai_result.get("Real", 0.0),
        plagiarism_result.get("plagiarism_percentage", 0.0),
        readability_result.get("readability_score", 0.0),
        readability_result.get("grade_level", 0.0),
        "completed",
    )

    for source in plagiarism_result.get("flagged_sources", []):
        source_id = uuid4()
        await execute(
            """
            INSERT INTO plagiarism_sources (id, report_id, source_url, similarity, matched_text)
            VALUES ($1, $2, $3, $4, $5)
            """,
            source_id,
            report_id,
            "https://duckduckgo.com",
            source.get("similarity", 0.0),
            source.get("sentence", ""),
        )

    report_row = await _fetch_report_for_document(doc_id, current_user.id)
    source_rows = await _fetch_sources_for_report(report_row["id"])
    return _build_analysis_result(report_row, source_rows)


@router.get("/reports/{doc_id}", response_model=AnalysisResult)
async def get_report(doc_id: UUID, current_user: UserResponse = Depends(me)) -> AnalysisResult:
    report_row = await _fetch_report_for_document(doc_id, current_user.id)
    source_rows = await _fetch_sources_for_report(report_row["id"])
    return _build_analysis_result(report_row, source_rows)


@router.get("/reports/{doc_id}/pdf")
async def download_report_pdf(doc_id: UUID, current_user: UserResponse = Depends(me)) -> Response:
    report_row = await _fetch_report_for_document(doc_id, current_user.id)
    source_rows = await _fetch_sources_for_report(report_row["id"])
    filename_row = await fetch_one(
        """
        SELECT filename
        FROM documents
        WHERE id = $1 AND user_id = $2
        """,
        doc_id,
        current_user.id,
    )
    if filename_row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")

    user_row = await fetch_one(
        """
        SELECT name
        FROM users
        WHERE id = $1
        """,
        current_user.id,
    )
    user_name = user_row["name"] if user_row is not None else current_user.name

    pdf_bytes = await run_in_threadpool(
        generate_pdf_report,
        dict(report_row),
        user_name,
        filename_row["filename"],
        [dict(row) for row in source_rows],
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=SecureAI_Report.pdf"},
    )