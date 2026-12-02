import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.core.database import Base, get_db
from app.core.config import DATABASE_URL

# ==============================================================================
# Suite de Pruebas Unitarias e Integración (tests/test_customer.py)
# ==============================================================================
# Este archivo contiene las pruebas automatizadas utilizando Pytest y TestClient 
# de FastAPI. Su propósito es validar el correcto funcionamiento de los endpoints 
# de la API simulando solicitudes HTTP reales contra la aplicación y conectándose 
# a la base de datos PostgreSQL de desarrollo.
# ==============================================================================

# Configuración del motor de prueba y sesión para la persistencia
test_engine = create_engine(DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    """
    Función de anulación (override) de la dependencia get_db.

    Sobre la anulación de get_db
    -------------------------------------------------------------------------
    En una aplicación FastAPI en ejecución normal, cada endpoint utiliza la función 
    `get_db` (definida en `app/core/database.py`) para conectarse a la base de datos 
    de producción o desarrollo principal mediante `SessionLocal`.

    Sin embargo, durante la ejecución de las pruebas unitarias y de integración con Pytest, 
    es altamente recomendable aislar el entorno o redirigir las conexiones hacia una 
    sesión de pruebas controlada. 

    Al hacer un `override` mediante `app.dependency_overrides[get_db] = override_get_db`, 
    le ordenamos explícitamente a FastAPI: 
    "Cada vez que un endpoint solicite una sesión de base de datos usando `Depends(get_db)`, 
    no ejecutes la función original; en su lugar, ejecuta esta función `override_get_db` 
    para entregarle la sesión `TestingSessionLocal`".

    Esto garantiza que:
    1. Las pruebas operen sobre el entorno configurado.
    2. Se garantice la apertura y el cierre seguro (`db.close()`) de la sesión 
       de pruebas en el bloque `finally` para cada solicitud simulada por `TestClient`.
    """
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()



# Sobrescribe la dependencia get_db en FastAPI para usar la base de datos de pruebas
app.dependency_overrides[get_db] = override_get_db

# Cliente de pruebas HTTP simuladas basado en Starlette/FastAPI
client = TestClient(app)



def test_create_customer():
    """
    Prueba unitaria para verificar la creación exitosa de un cliente.

    Valida que:
    - La solicitud POST a /customers devuelva un código HTTP 201 Created.
    - Los datos devueltos coincidan con los enviados.
    - El estado por defecto asignado sea 'PENDING'.
    - Se generen automáticamente los campos 'id' y 'created_at'.
    """
    response = client.post(
        "/customers",
        json={"name": "John Doe", "email": "johndoe@example.com"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "John Doe"
    assert data["email"] == "johndoe@example.com"
    assert data["status"] == "PENDING"
    assert "id" in data
    assert "created_at" in data


def test_create_customer_duplicate_email():
    """
    Prueba unitaria para verificar la regla de negocio de correos únicos.

    Valida que al intentar registrar un segundo cliente con un correo electrónico 
    ya existente, la API rechace la operación devolviendo un código HTTP 400 Bad Request.
    """
    # Primera creación exitosa
    client.post(
        "/customers",
        json={"name": "Jane Doe", "email": "janedoe@example.com"},
    )
    # Intento de creación duplicada con el mismo correo
    response = client.post(
        "/customers",
        json={"name": "Jane Duplicate", "email": "janedoe@example.com"},
    )
    assert response.status_code == 400
    assert "Ya existe un cliente" in response.json()["detail"]


def test_get_customers():
    """
    Prueba unitaria para verificar la obtención y el filtrado de clientes.

    Valida que:
    - La solicitud GET a /customers retorne un código HTTP 200 OK y una lista con registros.
    - El filtrado por query params (ej. /customers?status=PENDING) devuelva exclusivamente 
      los registros que cumplan con dicha condición de estado.
    """
    # Creación de un cliente adicional para asegurar volumen de datos
    client.post(
        "/customers",
        json={"name": "Bob Smith", "email": "bobsmith@example.com"},
    )
    # Obtención de todos los clientes
    response = client.get("/customers")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 2

    # Obtención de clientes filtrados por estado PENDING
    response_filtered = client.get("/customers?status=PENDING")
    assert response_filtered.status_code == 200
    filtered_data = response_filtered.json()
    assert all(c["status"] == "PENDING" for c in filtered_data)


def test_get_customer_by_id():
    """
    Prueba unitaria para verificar la recuperación de un cliente por su ID y el manejo de errores.

    Valida que:
    - Una solicitud GET a /customers/{customer_id} con un ID existente devuelva HTTP 200 OK 
      y el cliente correspondiente.
    - Una solicitud con un ID inexistente devuelva un código HTTP 404 Not Found.
    """
    # Creación previa del cliente para obtener su ID autogenerado
    res = client.post(
        "/customers",
        json={"name": "Alice Wonderland", "email": "alice@example.com"},
    )
    customer_id = res.json()["id"]

    # Consulta exitosa por ID
    response = client.get(f"/customers/{customer_id}")
    assert response.status_code == 200
    assert response.json()["id"] == customer_id
    assert response.json()["email"] == "alice@example.com"

    # Consulta con un ID inexistente (Debe retornar 404)
    response_404 = client.get("/customers/999999")
    assert response_404.status_code == 404
    assert "Cliente no encontrado" in response_404.json()["detail"]


def test_update_customer_status():
    """
    Prueba unitaria para verificar la actualización parcial de estado mediante PATCH.

    Valida que:
    - Una solicitud PATCH a /customers/{customer_id}/status con un estado válido ('ACTIVE') 
      actualice el registro exitosamente y retorne HTTP 200 OK.
    - Intentar actualizar un ID inexistente devuelva un código HTTP 404 Not Found.
    - Intentar actualizar con un estado no permitido devuelva un error de validación 
      HTTP 422 Unprocessable Entity provocado por el esquema Pydantic.
    """
    # Creación de cliente de prueba
    res = client.post(
        "/customers",
        json={"name": "Charlie Brown", "email": "charlie@example.com"},
    )
    customer_id = res.json()["id"]

    # Actualización exitosa de estado a ACTIVE
    response = client.patch(
        f"/customers/{customer_id}/status",
        json={"status": "ACTIVE"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "ACTIVE"

    # Actualización sobre un ID inexistente (Debe retornar 404)
    response_404 = client.patch(
        "/customers/999999/status",
        json={"status": "ACTIVE"},
    )
    assert response_404.status_code == 404

    # Actualización con un valor de estado inválido (Debe retornar 422 por validación Pydantic)
    response_invalid = client.patch(
        f"/customers/{customer_id}/status",
        json={"status": "INVALID_STATUS"},
    )
    assert response_invalid.status_code == 422


def test_health_check():
    """
    Prueba unitaria para verificar el endpoint de salud (Health Check).

    Valida que:
    - La solicitud GET a /health retorne un código HTTP 200 OK.
    - El cuerpo de la respuesta contenga exactamente `{"status": "ok"}`.
    """
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}




