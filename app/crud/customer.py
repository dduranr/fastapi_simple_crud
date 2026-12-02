from typing import Optional
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.models.customer import CustomerModel
from app.schemas.customer import CustomerCreate


def get_customer_by_email(db: Session, email: str) -> Optional[CustomerModel]:
    """Retrieve a customer by their email."""
    return db.query(CustomerModel).filter(CustomerModel.email == email).first()


def create_customer(db: Session, customer_data: CustomerCreate) -> CustomerModel:
    """Create a new customer in the database with PENDING status by default."""
    db_customer = CustomerModel(
        name=customer_data.name,
        email=customer_data.email,
        status="PENDING",
    )
    try:
        db.add(db_customer)
        db.commit()
        db.refresh(db_customer)
        return db_customer
    except IntegrityError:
        db.rollback()
        raise

