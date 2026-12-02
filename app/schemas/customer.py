from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class CustomerCreate(BaseModel):
    """Pydantic schema for creating a customer."""

    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr


class CustomerResponse(BaseModel):
    """Pydantic schema for customer response."""

    id: int
    name: str
    email: str
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

