from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.core.database import get_db
from app.schemas.customer import CustomerCreate, CustomerResponse
from app.crud.customer import create_customer, get_customer_by_email

# ==============================================================================
# Router y Endpoints de Clientes (app/api/v1/endpoints/customer.py)
# ==============================================================================
# Este módulo define las rutas (endpoints) HTTP de la API relacionadas con los 
# clientes, aplicando el patrón MVC.
# Se encarga de recibir las peticiones de los clientes HTTP, validar payloads 
# mediante esquemas Pydantic, invocar la capa CRUD y gestionar los códigos de 
# estado y excepciones HTTP.
# ==============================================================================

router = APIRouter(prefix="/customers", tags=["customers"])


@router.post("", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
def create_new_customer(customer_in: CustomerCreate, db: Session = Depends(get_db)):
    """
    Endpoint HTTP POST para registrar y crear un nuevo cliente en el sistema.

    Flujo de ejecución:
    1. Valida el JSON de entrada contra el esquema Pydantic CustomerCreate.
    2. Verifica mediante la capa CRUD si ya existe un cliente registrado con el mismo correo.
    3. Si el correo ya está registrado, lanza una HTTPException con código 400 Bad Request.
    4. Si no existe, invoca la función create_customer para persistir el nuevo registro 
       en la base de datos (con estado 'PENDING' por defecto).
    5. Serializa el objeto ORM resultante a través del esquema CustomerResponse y 
       retorna la respuesta HTTP con código 201 Created.

    Args:
        customer_in (CustomerCreate): Datos de entrada validados del nuevo cliente.
        db (Session): Sesión de base de datos inyectada mediante dependencias de FastAPI.

    Returns:
        CustomerResponse: El cliente recién creado serializado según el esquema de salida.

    Raises:
        HTTPException (400 Bad Request): Si el correo electrónico ya está registrado o 
        si ocurre un error de integridad a nivel de base de datos.
    """
    existing_customer = get_customer_by_email(db, email=customer_in.email)
    if existing_customer:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ya existe un cliente con ese email.",
        )
    try:
        new_customer = create_customer(db=db, customer_data=customer_in)
        return new_customer
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ocurrió un error al crear el cliente.",
        )

