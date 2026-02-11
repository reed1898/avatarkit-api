"""
Quota usage model
"""
import uuid
from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class QuotaUsage(Base):
    __tablename__ = "quota_usage"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    resource = Column(String(20), nullable=False)  # image, voice, video
    amount = Column(Integer, default=1, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", backref="quota_usage")
    
    # Indexes
    __table_args__ = (
        Index('idx_quota_user_resource', 'user_id', 'resource'),
        Index('idx_quota_created_at', 'created_at'),
    )
    
    def __repr__(self):
        return f"<QuotaUsage(user_id={self.user_id}, resource={self.resource}, amount={self.amount})>"
