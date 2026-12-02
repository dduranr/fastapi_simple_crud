from datetime import datetime
from sqlalchemy import Column, DateTime, String, Identity
from app.core.database import Base


class CustomerModel(Base):
    """SQLAlchemy model for the 'clientes' table."""

    __tablename__ = "clientes"

    id = Column(
        "id",
        Identity(always=True),
        primary_key=True,
        index=True,
    )
    name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False, unique=True, index=True)
    status = Column(String(20), nullable=False, default="PENDING")
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
