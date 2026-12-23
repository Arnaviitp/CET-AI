"""
IITP CET AI — Course-Wise Academic Book Recommendations API Router (/api/books)
--------------------------------------------------------------------------------
Provides endpoints for retrieving essential, highly recognized core textbooks
curated for students enrolled in CET IIT Patna degree programs (CSDA, AICS, BBA, MBA, etc.).
"""

import asyncio
import uuid
import json
import logging
from typing import Optional
from fastapi import APIRouter, HTTPException, Query, status

from ..config import settings
from ..models.schemas import (
    BookRecommendationRequest,
    BookRecommendationResponse,
    SupportedCoursesResponse,
    CourseInfoItem
)
from ..services.book_recommender_service import book_recommender_service
from ..database import save_study_artifact, get_latest_study_artifact

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/books", tags=["Academic Book Recommendations"])

@router.get(
    "/courses",
    response_model=SupportedCoursesResponse,
    summary="List Supported CET IIT Patna Programs",
    description="Returns all active degree programs at CET IIT Patna along with acronyms and academic levels."
)
async def list_supported_courses():
    courses = book_recommender_service.get_supported_courses()
    return SupportedCoursesResponse(
        total=len(courses),
        courses=[CourseInfoItem(**c) for c in courses]
    )

@router.post(
    "/recommend",
    response_model=BookRecommendationResponse,
    summary="Get AI Book Recommendations (POST)",
    description="Validates the course against CET IIT Patna programs, calls Google Gemini with strict schema, and returns curated essential textbooks (default 6, up to 12)."
)
async def recommend_books_post(req: BookRecommendationRequest):
    loop = asyncio.get_running_loop()
    timeout_s = max(settings.LLM_TIMEOUT_SECONDS, 20)
    try:
        result = await asyncio.wait_for(
            loop.run_in_executor(
                None,
                book_recommender_service.get_gemini_book_recommendations,
                req.course,
                req.count,
                req.refresh
            ),
            timeout=timeout_s
        )
    except asyncio.TimeoutError:
        logger.warning(f"Book recommendations timed out after {timeout_s}s for '{req.course}'. Falling back to curated catalog.")
        matched = book_recommender_service.validate_course_input(req.course)
        from ..services.book_recommender_service import CURATED_COURSE_BOOKS, VALID_CET_COURSES
        if matched and CURATED_COURSE_BOOKS.get(matched):
            result = {
                "status": "success",
                "course": matched,
                "data": CURATED_COURSE_BOOKS[matched][:req.count],
                "source": "curated-cet-curriculum"
            }
        else:
            result = {
                "status": "error",
                "message": f"Request timed out while generating recommendations for '{req.course}'.",
                "supported_programs": sorted(list(VALID_CET_COURSES))
            }
    
    # If successful and attached to a notebook, save as artifact
    if result.get("status") == "success" and req.notebook_id:
        try:
            art_id = f"art-books-{uuid.uuid4().hex[:10]}"
            content_str = json.dumps({
                "course": result.get("course"),
                "books": result.get("data", []),
                "source": result.get("source", "gemini-2.5-flash")
            })
            save_study_artifact(
                artifact_id=art_id,
                notebook_id=req.notebook_id,
                document_id=None,
                artifact_type="bookRecommendations",
                content_json=content_str
            )
        except Exception as e:
            logger.warning(f"Could not persist book recommendations to notebook {req.notebook_id}: {e}")

    return BookRecommendationResponse(
        status=result.get("status", "error"),
        course=result.get("course"),
        data=result.get("data", []),
        message=result.get("message"),
        source=result.get("source", "gemini-2.5-flash"),
        supported_programs=result.get("supported_programs")
    )

@router.get(
    "/recommend",
    response_model=BookRecommendationResponse,
    summary="Get AI Book Recommendations (GET)",
    description="GET variant to retrieve recommendations via query string."
)
async def recommend_books_get(
    course: str = Query(..., min_length=1, description="Course name or acronym (e.g., CSDA, AICS, BBA, MBA)"),
    notebook_id: Optional[str] = Query(None, description="Optional notebook ID"),
    count: int = Query(6, ge=3, le=12, description="Number of textbook recommendations (3 to 12)"),
    refresh: bool = Query(False, description="Bypass cache to regenerate fresh recommendations")
):
    req = BookRecommendationRequest(course=course, notebook_id=notebook_id, count=count, refresh=refresh)
    return await recommend_books_post(req)

@router.get(
    "/notebook/{notebook_id}",
    summary="Get Saved Book Recommendations for Notebook",
    description="Retrieves the latest saved book recommendations artifact for a given notebook."
)
async def get_notebook_book_recommendations(notebook_id: str):
    artifact = get_latest_study_artifact(notebook_id=notebook_id, artifact_type="bookRecommendations")
    if not artifact:
        return {"status": "none", "notebook_id": notebook_id, "data": None}
    
    try:
        content_parsed = json.loads(artifact["content_json"]) if artifact.get("content_json") else None
    except Exception:
        content_parsed = artifact.get("content_json")

    return {
        "status": "success",
        "notebook_id": notebook_id,
        "artifact_id": artifact.get("id"),
        "created_at": str(artifact.get("created_at")),
        "content": content_parsed
    }
