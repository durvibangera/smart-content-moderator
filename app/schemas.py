from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# Request Schemas
class TextModerationRequest(BaseModel):
    user_email: EmailStr
    text: str


class ImageModerationRequest(BaseModel):
    user_email: EmailStr
    # Image will be handled as multipart form data


# Response Schemas
class ModerationResultResponse(BaseModel):
    id: int
    classification: str
    confidence_score: int
    reasoning: str
    ai_service_used: str
    processing_time_ms: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class ModerationRequestResponse(BaseModel):
    id: int
    user_email: str
    content_type: str
    created_at: datetime
    result: Optional[ModerationResultResponse] = None
    
    class Config:
        from_attributes = True


class TaskResponse(BaseModel):
    task_id: str
    message: str = "Task submitted successfully"
    status: str = "accepted"


class NotificationLogResponse(BaseModel):
    id: int
    notification_type: str
    recipient: str
    status: str
    error_message: Optional[str] = None
    sent_at: datetime
    
    class Config:
        from_attributes = True


class AnalyticsSummaryResponse(BaseModel):
    user_email: str
    total_requests: int
    safe_content_count: int
    toxic_content_count: int
    inappropriate_content_count: int
    average_confidence_score: float
    total_processing_time_ms: int
    requests_by_type: dict[str, int]
    
    class Config:
        from_attributes = True


# Error Response Schema
class ErrorResponse(BaseModel):
    detail: str
    error_code: Optional[str] = None
