from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.core.database import get_db
from app.schemas.customer import CustomerCreate, CustomerResponse, CustomerStatusUpdate
from app.crud.customer import (
    create_customer,
    get_customer_by_email,
    get_customer_by_id,
    get_customers,
    update_customer_status,
)

# ==============================================================================
# Router y Endpoints de Clientes (app/api/v1/endpoints/customer.py)
# ==============================================================================
# Este módulo define las rutas (endpoints) HTTP de la API relacionadas con los 
# clientes, aplicando el patrón MVC (Capa de Vista / Controlador HTTP).
# Se encarga de recibir las peticiones de los clientes HTTP, validar payloads 
# mediante esquemas Pydantic, invocar la capa CRUD y gestionar los códigos de 
# estado y excepciones HTTP.
# ==============================================================================

router = APIRouter(prefix="/customers", tags=["customers"])


@router.get("", response_model=List[CustomerResponse], status_code=status.HTTP_200_OK)
def read_customers(
    status: Optional[str] = Query(None, description="Filtro opcional por estado del cliente"),
    db: Session = Depends(get_db),
):
    """
    Endpoint HTTP GET para listar todos los registros de clientes almacenados en la base de datos.

    Soporta filtrado opcional mediante parámetro query string (ej. `GET /customers?status=ACTIVE`).

    Args:
        status (Optional[str]): Filtro opcional por estado del cliente utilizando el componente Query de FastAPI.
        db (Session): Sesión de base de datos inyectada mediante dependencias.

    Returns:
        List[CustomerResponse]: Lista de clientes serializados según el esquema de salida.
    """
    customers = get_customers(db=db, status=status)
    return customers


@router.get("/{customer_id}", response_model=CustomerResponse, status_code=status.HTTP_200_OK)
def read_customer_by_id(customer_id: int, db: Session = Depends(get_db)):
    """
    Endpoint HTTP GET para obtener un cliente específico utilizando su identificador único (ID).

    Args:
        customer_id (int): ID único numérico del cliente en la ruta URL (`/customers/{customer_id}`).
        db (Session): Sesión de base de datos inyectada mediante dependencias.

    Returns:
        CustomerResponse: El cliente encontrado serializado según el esquema de salida.

    Raises:
        HTTPException (404 Not Found): Si no existe ningún cliente con el ID especificado.
    """
    customer = get_customer_by_id(db=db, customer_id=customer_id)
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cliente no encontrado.",
        )
    return customer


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


@router.patch("/{customer_id}/status", response_model=CustomerResponse, status_code=status.HTTP_200_OK)
def update_status(customer_id: int, status_in: CustomerStatusUpdate, db: Session = Depends(get_db)):
    """
    Endpoint HTTP PATCH para actualizar exclusivamente el estado (status) de un cliente específico.

    Args:
        customer_id (int): ID único numérico del cliente en la ruta URL (`/customers/{customer_id}/status`).
        status_in (CustomerStatusUpdate): Esquema Pydantic que valida el nuevo estado ('ACTIVE', 'PENDING', 'BLOCKED').
        db (Session): Sesión de base de datos inyectada mediante dependencias.

    Returns:
        CustomerResponse: El cliente actualizado serializado según el esquema de salida.

    Raises:
        HTTPException (404 Not Found): Si no existe ningún cliente con el ID especificado.
    """
    customer = get_customer_by_id(db=db, customer_id=customer_id)
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cliente no encontrado.",
        )
    updated_customer = update_customer_status(db=db, customer=customer, new_status=status_in.status)
    return updated_customer



