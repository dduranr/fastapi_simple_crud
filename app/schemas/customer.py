from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class CustomerCreate(BaseModel):
    """
    Esquema Pydantic para la creación de un cliente (datos de entrada/payload).
    """

    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr


class CustomerStatusUpdate(BaseModel):
    """
    Esquema Pydantic para actualizar exclusivamente el estado (status) de un cliente.
    Valida que el estado proporcionado pertenezca a los valores permitidos en la BD:
    'ACTIVE', 'PENDING' o 'BLOCKED'.
    """

    status: str = Field(..., pattern="^(ACTIVE|PENDING|BLOCKED)$")


class CustomerResponse(BaseModel):
    """
    Esquema Pydantic para la respuesta de un cliente (datos de salida).

    Detalles sobre el Schema y el Modelo?
    - Un Schema de Pydantic define la estructura, validación, tipos de datos y 
      reglas de serialización para los datos que entran y salen a través de los 
      endpoints HTTP de FastAPI (API contracts).
    - Diferencia clave con el Modelo SQLAlchemy: Mientras que el Modelo (ORM) 
      gestiona la persistencia y la interacción directa con las tablas de la base 
      de datos relacional, el Schema valida los datos JSON recibidos del cliente 
      web y formatea la respuesta devuelta por la API.
    - ¿Qué función juega Pydantic aquí? Pydantic actúa como el motor de validación 
      de tipos en tiempo de ejecución. Garantiza automáticamente que los datos 
      cumplan con los tipos esperados (por ejemplo, validando formato de correo 
      con EmailStr o longitudes con Field) y convierte objetos ORM en diccionarios 
      JSON compatibles gracias a la configuración de conversión de atributos.
    """

    id: int
    name: str
    email: str
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)



