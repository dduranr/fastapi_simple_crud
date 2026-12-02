from typing import List, Optional
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.models.customer import CustomerModel
from app.schemas.customer import CustomerCreate

# ==============================================================================
# Lógica de Acceso a Datos y Operaciones CRUD (app/crud/customer.py)
# ==============================================================================
# Este módulo contiene las funciones encargadas de interactuar directamente con 
# la base de datos utilizando SQLAlchemy, aplicando el patrón MVC.
# ==============================================================================


def get_customer_by_email(db: Session, email: str) -> Optional[CustomerModel]:
    """
    Busca y recupera un cliente registrado en la base de datos según su dirección de correo electrónico.

    Args:
        db (Session): Sesión activa de SQLAlchemy para la consulta.
        email (str): Correo electrónico único del cliente a buscar.

    Returns:
        Optional[CustomerModel]: El registro encontrado en la base de datos mapeado como un 
        objeto (instancia) de la clase CustomerModel de SQLAlchemy (que representa una fila 
        de la tabla 'clientes'), o None si no existe ningún registro con dicho correo.
    """
    return db.query(CustomerModel).filter(CustomerModel.email == email).first()


def get_customer_by_id(db: Session, customer_id: int) -> Optional[CustomerModel]:
    """
    Busca y recupera un cliente registrado en la base de datos según su identificador único (ID).

    Args:
        db (Session): Sesión activa de SQLAlchemy para la consulta.
        customer_id (int): Identificador único numérico del cliente.

    Returns:
        Optional[CustomerModel]: El registro encontrado en la base de datos mapeado como un 
        objeto (instancia) de la clase CustomerModel de SQLAlchemy, o None si no existe.
    """
    return db.query(CustomerModel).filter(CustomerModel.id == customer_id).first()


def get_customers(db: Session, status: Optional[str] = None) -> List[CustomerModel]:
    """
    Recupera una lista de todos los clientes registrados en la base de datos, 
    con la opción de filtrar opcionalmente por su estado (status).

    Args:
        db (Session): Sesión activa de SQLAlchemy para la consulta.
        status (Optional[str]): Filtro opcional por estado del cliente (ej. 'ACTIVE', 'PENDING', 'BLOCKED').

    Returns:
        List[CustomerModel]: Lista de objetos CustomerModel que coinciden con los criterios.
    """
    query = db.query(CustomerModel)
    if status is not None:
        query = query.filter(CustomerModel.status == status)
    return query.all()


def create_customer(db: Session, customer_data: CustomerCreate) -> CustomerModel:
    """
    Crea y almacena un nuevo registro de cliente en la base de datos.

    Asigna automáticamente el estado 'PENDING' por defecto al nuevo cliente y 
    gestiona explícitamente la transacción de base de datos (commit, refresh y rollback 
    en caso de violación de restricciones de integridad).

    Args:
        db (Session): Sesión activa de SQLAlchemy.
        customer_data (CustomerCreate): Esquema Pydantic validado con los datos 
        de entrada del cliente (nombre y correo).

    Returns:
        CustomerModel: El nuevo registro insertado en la base de datos, devuelto en forma 
        de objeto (instancia) del modelo CustomerModel de SQLAlchemy con sus atributos 
        actualizados (incluyendo el ID autogenerado y la fecha de creación).

    Raises:
        IntegrityError: Si ocurre un conflicto de unicidad (por ejemplo, correo duplicado) 
        u otra violación de restricciones de integridad a nivel de base de datos.
    """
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



