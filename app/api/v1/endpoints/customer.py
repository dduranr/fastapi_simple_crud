from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.core.database import get_db
from app.schemas.customer import CustomerCreate, CustomerResponse
from app.crud.customer import create_customer, get_customer_by_email

router = APIRouter(prefix="/customers", tags=["customers"])


@router.post("", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
def create_new_customer(customer_in: CustomerCreate, db: Session = Depends(get_db)):
    """Create a new customer with PENDING status by default."""
    existing_customer = get_customer_by_email(db, email=customer_in.email)
    if existing_customer:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A customer with this email already exists.",
        )
    try:
        new_customer = create_customer(db=db, customer_data=customer_in)
        return new_customer
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Database integrity error occurred while creating customer.",
        )
