from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from app.db.database import get_db
from app.models import ModerationRequest, ModerationResult
from app.schemas import AnalyticsSummaryResponse
from typing import Optional

router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])


@router.get("/summary", response_model=AnalyticsSummaryResponse)
async def get_analytics_summary(
    user_email: str = Query(..., description="User email to get analytics for"),
    db: AsyncSession = Depends(get_db)
):
    """Get analytics summary for a specific user"""
    try:
        # Get total requests for the user
        total_requests_result = await db.execute(
            select(func.count(ModerationRequest.id)).where(
                ModerationRequest.user_email == user_email
            )
        )
        total_requests = total_requests_result.scalar() or 0
        
        # Get requests by content type
        requests_by_type_result = await db.execute(
            select(
                ModerationRequest.content_type,
                func.count(ModerationRequest.id)
            ).where(
                ModerationRequest.user_email == user_email
            ).group_by(ModerationRequest.content_type)
        )
        requests_by_type = dict(requests_by_type_result.fetchall())
        
        # Get moderation results with classification counts
        results_query = select(
            ModerationResult.classification,
            func.count(ModerationResult.id),
            func.avg(ModerationResult.confidence_score),
            func.sum(ModerationResult.processing_time_ms)
        ).join(
            ModerationRequest, ModerationResult.request_id == ModerationRequest.id
        ).where(
            ModerationRequest.user_email == user_email
        ).group_by(ModerationResult.classification)
        
        results = await db.execute(results_query)
        results_data = results.fetchall()
        
        # Initialize counters
        safe_content_count = 0
        toxic_content_count = 0
        inappropriate_content_count = 0
        total_confidence_score = 0
        total_processing_time_ms = 0
        result_count = 0
        
        # Process results
        for classification, count, avg_confidence, total_time in results_data:
            if classification == "safe":
                safe_content_count = count
            elif classification == "toxic":
                toxic_content_count = count
            elif classification == "inappropriate":
                inappropriate_content_count = count
            
            total_confidence_score += (avg_confidence or 0) * count
            total_processing_time_ms += total_time or 0
            result_count += count
        
        # Calculate averages
        average_confidence_score = (
            total_confidence_score / result_count if result_count > 0 else 0
        )
        
        return AnalyticsSummaryResponse(
            user_email=user_email,
            total_requests=total_requests,
            safe_content_count=safe_content_count,
            toxic_content_count=toxic_content_count,
            inappropriate_content_count=inappropriate_content_count,
            average_confidence_score=round(average_confidence_score, 2),
            total_processing_time_ms=total_processing_time_ms,
            requests_by_type=requests_by_type
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to get analytics summary: {str(e)}"
        )
