from datetime import datetime
from typing import List, Literal, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, HttpUrl


class UserBase(BaseModel):
    email: EmailStr
    name: str = Field(max_length=200)
    role: Literal["student", "faculty", "admin"] = "student"


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    refresh_token: Optional[str] = None


class TokenData(BaseModel):
    email: Optional[str] = None
    user_id: Optional[UUID] = None
    role: Optional[str] = None


class PlagiarismSource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    analysis_id: UUID
    source_url: HttpUrl
    source_title: Optional[str] = Field(default=None, max_length=500)
    snippet: Optional[str] = None
    matched_text: Optional[str] = None
    similarity_score: float = Field(ge=0.0, le=1.0)
    created_at: Optional[datetime] = None


class AnalysisResult(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    document_id: UUID
    document_text: Optional[str] = None
    ai_score: float = Field(ge=0.0, le=1.0)
    human_score: float = Field(ge=0.0, le=1.0)
    grade_level: Optional[float] = Field(default=None, ge=0.0)
    plagiarism_score: float = Field(ge=0.0, le=1.0)
    readability_score: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    overall_score: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    verdict: Optional[str] = Field(default=None, max_length=100)
    status: Literal["pending", "completed", "failed"] = "pending"
    summary: Optional[str] = None
    sources: List[PlagiarismSource] = Field(default_factory=list)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
