from datetime import datetime
from sqlalchemy import Column, DateTime, String, Identity
from app.core.database import Base


class CustomerModel(Base):
    """
    Modelo de SQLAlchemy (ORM) para la tabla 'clientes'.
    
    ¿Sobre un Modelo ORM?
    Un modelo es una clase de Python que representa una tabla física dentro de la 
    base de datos relacional (en este caso, la tabla 'clientes'). Cada atributo 
    definido en la clase (como id, name, email, etc.) está mapeado directamente a 
    una columna de dicha tabla, permitiendo realizar operaciones de base de datos 
    (consultas, inserciones, actualizaciones) utilizando objetos de Python en lugar 
    de escribir consultas SQL crudas.
    """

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

