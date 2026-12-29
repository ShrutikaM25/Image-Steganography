from sqlalchemy import Column, String, DateTime, Integer, Boolean, UUID
from sqlalchemy.sql import func
import uuid
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class Job(Base):
    __tablename__ = "jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    job_type = Column(String, nullable=False)  # encode/decode/batch_encode
    status = Column(String, default="pending")  # pending/processing/completed/failed
    file_url = Column(String)
    output_url = Column(String)
    algorithm = Column(String, default="lsb")  # lsb/dct/dwt/lsb-video/lsb-audio
    file_type = Column(String)  # image/video/audio/batch
    error_message = Column(String, nullable=True)
    task_id = Column(String, nullable=True, index=True)  # Celery task ID
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
