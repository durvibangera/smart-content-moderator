from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.database import get_db
from app.models import ModerationRequest, ModerationResult
from app.schemas import TextModerationRequest, TaskResponse, ModerationRequestResponse
from app.tasks import moderate_text_task, moderate_image_task
from app.services import hash_service
from typing import Optional
import uuid

router = APIRouter(prefix="/api/v1/moderate", tags=["moderation"])


@router.post("/text", response_model=TaskResponse)
async def moderate_text(
    request: TextModerationRequest,
    db: AsyncSession = Depends(get_db)
):
    """Submit text content for moderation"""
    try:
        # Generate content hash
        content_hash = hash_service.generate_text_hash(request.text)
        
        # Check if we already have a moderation request for this content
        existing_result = await db.execute(
            select(ModerationRequest).where(ModerationRequest.content_hash == content_hash)
        )
        existing_request = existing_result.scalar_one_or_none()
        
        if existing_request:
            # Return existing result if available
            if existing_request.result:
                return TaskResponse(
                    task_id=str(existing_request.id),
                    message="Content already moderated",
                    status="completed"
                )
            else:
                # Task is still processing
                return TaskResponse(
                    task_id=str(existing_request.id),
                    message="Content moderation in progress",
                    status="processing"
                )
        
        # Create new moderation request
        moderation_request = ModerationRequest(
            user_email=request.user_email,
            content_type="text",
            content_hash=content_hash
        )
        
        db.add(moderation_request)
        await db.commit()
        await db.refresh(moderation_request)
        
        # Dispatch background task
        task = moderate_text_task.delay(moderation_request.id, request.text)
        
        return TaskResponse(
            task_id=str(moderation_request.id),
            message="Text moderation task submitted successfully",
            status="accepted"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to submit moderation request: {str(e)}")


@router.post("/image", response_model=TaskResponse)
async def moderate_image(
    user_email: str = Form(...),
    image: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """Submit image content for moderation"""
    try:
        # Validate file type
        if not image.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read image data
        image_data = await image.read()
        
        # Generate content hash
        content_hash = hash_service.generate_image_hash(image_data)
        
        # Check if we already have a moderation request for this content
        existing_result = await db.execute(
            select(ModerationRequest).where(ModerationRequest.content_hash == content_hash)
        )
        existing_request = existing_result.scalar_one_or_none()
        
        if existing_request:
            # Return existing result if available
            if existing_request.result:
                return TaskResponse(
                    task_id=str(existing_request.id),
                    message="Content already moderated",
                    status="completed"
                )
            else:
                # Task is still processing
                return TaskResponse(
                    task_id=str(existing_request.id),
                    message="Content moderation in progress",
                    status="processing"
                )
        
        # Create new moderation request
        moderation_request = ModerationRequest(
            user_email=user_email,
            content_type="image",
            content_hash=content_hash
        )
        
        db.add(moderation_request)
        await db.commit()
        await db.refresh(moderation_request)
        
        # Dispatch background task
        task = moderate_image_task.delay(moderation_request.id, image_data)
        
        return TaskResponse(
            task_id=str(moderation_request.id),
            message="Image moderation task submitted successfully",
            status="accepted"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to submit moderation request: {str(e)}")


@router.get("/status/{request_id}", response_model=ModerationRequestResponse)
async def get_moderation_status(
    request_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get the status and result of a moderation request"""
    try:
        result = await db.execute(
            select(ModerationRequest).where(ModerationRequest.id == request_id)
        )
        request = result.scalar_one_or_none()
        
        if not request:
            raise HTTPException(status_code=404, detail="Moderation request not found")
        
        return request
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get moderation status: {str(e)}")
