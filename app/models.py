from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base


class ModerationRequest(Base):
    __tablename__ = "moderation_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    user_email = Column(String(255), nullable=False, index=True)
    content_type = Column(String(50), nullable=False)  # 'text' or 'image'
    content_hash = Column(String(64), nullable=False)  # Hash of content for deduplication
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    result = relationship("ModerationResult", back_populates="request", uselist=False)
    notifications = relationship("NotificationLog", back_populates="request")


class ModerationResult(Base):
    __tablename__ = "moderation_results"
    
    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(Integer, ForeignKey("moderation_requests.id"), nullable=False)
    classification = Column(String(50), nullable=False)  # 'safe', 'toxic', 'inappropriate'
    confidence_score = Column(Integer, nullable=False)  # 0-100
    reasoning = Column(Text, nullable=False)
    ai_service_used = Column(String(50), nullable=False)  # 'openai', 'gemini'
    processing_time_ms = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    request = relationship("ModerationRequest", back_populates="result")


class NotificationLog(Base):
    __tablename__ = "notification_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(Integer, ForeignKey("moderation_requests.id"), nullable=False)
    notification_type = Column(String(50), nullable=False)  # 'slack', 'email'
    recipient = Column(String(255), nullable=False)
    status = Column(String(50), nullable=False)  # 'sent', 'failed'
    error_message = Column(Text, nullable=True)
    sent_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    request = relationship("ModerationRequest", back_populates="notifications")
