# app/tasks.py

import asyncio
import time
from celery import Celery, Task
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.db.database import AsyncSessionLocal
from app.models import ModerationRequest, ModerationResult, NotificationLog
from app.services import ai_moderation_service, notification_service


# --- Custom Async Task Class ---
# This is a more robust way to run async code inside Celery
class AsyncTask(Task):
    def __call__(self, *args, **kwargs):
        asyncio.run(self.run(*args, **kwargs))

    async def run(self, *args, **kwargs):
        raise NotImplementedError


# --- Celery App Instance ---
celery_app = Celery(
    "content_moderator",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend
)

celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
)


# --- Celery Tasks ---

@celery_app.task(base=AsyncTask)
async def moderate_text_task(request_id: int, text: str):
    """Background task to moderate text content"""
    start_time = time.time()
    async with AsyncSessionLocal() as session:
        try:
            result = await session.execute(
                select(ModerationRequest).where(ModerationRequest.id == request_id)
            )
            request = result.scalar_one()
            
            classification, confidence, reasoning = await ai_moderation_service.moderate_text(text)
            request.status = "completed"
            
        except Exception as e:
            print(f"Error during AI moderation for request_id {request_id}: {e}")
            await session.rollback()
            classification, confidence, reasoning = "safe", 50, "AI service failed or errored."
            result = await session.execute(
                select(ModerationRequest).where(ModerationRequest.id == request_id)
            )
            request = result.scalar_one()
            request.status = "failed"
        
        processing_time_ms = int((time.time() - start_time) * 1000)
        
        moderation_result = ModerationResult(
            request_id=request.id,
            classification=classification,
            confidence_score=confidence,
            reasoning=reasoning,
            ai_service_used=settings.ai_service,
            processing_time_ms=processing_time_ms,
        )
        session.add(moderation_result)
        
        if classification not in ["safe"]:
            await _send_notifications(
                session, request.id, request.user_email, "text", classification, reasoning
            )

        await session.commit()


@celery_app.task(base=AsyncTask)
async def moderate_image_task(request_id: int, image_data_bytes: bytes):
    """Background task to moderate image content"""
    start_time = time.time()
    async with AsyncSessionLocal() as session:
        try:
            result = await session.execute(
                select(ModerationRequest).where(ModerationRequest.id == request_id)
            )
            request = result.scalar_one()

            classification, confidence, reasoning = await ai_moderation_service.moderate_image(image_data_bytes)
            request.status = "completed"

        except Exception as e:
            print(f"Error during AI moderation for request_id {request_id}: {e}")
            await session.rollback()
            classification, confidence, reasoning = "safe", 50, "AI service failed or errored."
            result = await session.execute(
                select(ModerationRequest).where(ModerationRequest.id == request_id)
            )
            request = result.scalar_one()
            request.status = "failed"

        processing_time_ms = int((time.time() - start_time) * 1000)

        moderation_result = ModerationResult(
            request_id=request.id,
            classification=classification,
            confidence_score=confidence,
            reasoning=reasoning,
            ai_service_used=settings.ai_service,
            processing_time_ms=processing_time_ms,
        )
        session.add(moderation_result)

        if classification not in ["safe"]:
            await _send_notifications(
                session, request.id, request.user_email, "image", classification, reasoning
            )

        await session.commit()


async def _send_notifications(session: AsyncSession, request_id: int, user_email: str,
                              content_type: str, classification: str, reasoning: str):
    """Send and log notifications for flagged content"""
    
    slack_success = await notification_service.send_slack_notification(
        user_email, content_type, classification, reasoning
    )
    session.add(NotificationLog(
        request_id=request_id,
        notification_type="slack",
        recipient=settings.slack_channel_id,
        status="sent" if slack_success else "failed"
    ))
    
    email_success = await notification_service.send_email_notification(
        user_email, content_type, classification, reasoning
    )
    session.add(NotificationLog(
        request_id=request_id,
        notification_type="email",
        recipient=user_email,
        status="sent" if email_success else "failed"
    ))