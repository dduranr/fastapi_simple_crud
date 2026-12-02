# FastAPI Simple CRUD

Aplicación basada en **Python 3.11**, **FastAPI**, **SQLAlchemy** y **PostgreSQL** estructurada bajo el patrón **MVC**.

## Estructura del Proyecto
* `app/`: Directorio principal de la aplicación.
  * `api/`: Routers y endpoints de la API (v1, customers, health).
  * `core/`: Configuración, conexión y dependencias de base de datos (`config.py`, `database.py`).
  * `models/`: Modelos ORM de SQLAlchemy.
  * `schemas/`: Esquemas de validación y serialización de Pydantic.
  * `crud/`: Funciones de acceso a datos y operaciones CRUD.
* `tests/`: Pruebas unitarias e integración.
  * `unit_tests.py`: Suite de pruebas automatizadas con Pytest.

---

## 1. Dependencias Requeridas
Las librerías y herramientas principales utilizadas en este proyecto son:
* **FastAPI**: Framework web moderno y de alto rendimiento para construir APIs.
* **Uvicorn / FastAPI CLI**: Servidor ASGI / CLI para la ejecución de la aplicación.
* **SQLAlchemy (v2+)**: ORM para la interacción con la base de datos relacional.
* **Psycopg2-binary**: Conector (driver DBAPI) para PostgreSQL.
* **Pydantic (v2+)**: Validación de datos y esquemas tipados.
* **Python-dotenv**: Gestión de variables de entorno mediante archivos `.env`.
* **Pytest & HTTPX**: Framework y cliente HTTP para la ejecución de pruebas unitarias.

---

## 2. Instrucciones de Ejecución del Aplicativo
1. **Activar el entorno virtual** (creado previamente con Python 3.11):
   ```sql
    CREATE TABLE public.clientes (
        id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        name       VARCHAR(255) NOT NULL,
        email      VARCHAR(255) NOT NULL UNIQUE,
        status     VARCHAR(20)  NOT NULL DEFAULT 'PENDING',
        created_at TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,

        CONSTRAINT chk_clientes_status
            CHECK (status IN ('ACTIVE', 'PENDING', 'BLOCKED'))
    );
   ```
---

## 3. Instrucciones de Ejecución del Aplicativo
1. **Activar el entorno virtual** (creado previamente con Python 3.11):
   ```bash
   source venv/bin/activate
   ```
2. **Ejecutar la aplicación en modo desarrollo**:
   ```bash
   fastapi dev app/main.py
   ```
   *(La API estará disponible en `http://127.0.0.1:8000` y la documentación interactiva en Swagger UI en `http://127.0.0.1:8000/docs`)*

---

## 4. Ejemplos Básicos de Consumo de la API

### A. Verificar estado de salud (Health Check)
* **Petición**: `GET /health`
* **Ejemplo con cURL**:
  ```bash
  curl -X GET "http://127.0.0.1:8000/health"
  ```
* **Respuesta esperada (`200 OK`)**:
  ```json
  {"status": "ok"}
  ```

### B. Crear un nuevo cliente
* **Petición**: `POST /customers`
* **Ejemplo con cURL**:
  ```bash
  curl -X POST "http://127.0.0.1:8000/customers" \
       -H "Content-Type: application/json" \
       -d '{"name": "Ana Pérez", "email": "ana.perez@example.com"}'
  ```
* **Respuesta esperada (`201 Created`)**:
  ```json
  {
    "id": 1,
    "name": "Ana Pérez",
    "email": "ana.perez@example.com",
    "status": "PENDING",
    "created_at": "2026-12-02T10:00:00Z"
  }
  ```

### C. Listar todos los clientes (con filtro opcional por status)
* **Petición**: `GET /customers` o `GET /customers?status=PENDING`
* **Ejemplo con cURL**:
  ```bash
  curl -X GET "http://127.0.0.1:8000/customers?status=PENDING"
  ```

### D. Obtener un cliente por su ID
* **Petición**: `GET /customers/{customer_id}`
* **Ejemplo con cURL**:
  ```bash
  curl -X GET "http://127.0.0.1:8000/customers/1"
  ```

### E. Actualizar el status de un cliente
* **Petición**: `PATCH /customers/{customer_id}/status`
* **Ejemplo con cURL**:
  ```bash
  curl -X PATCH "http://127.0.0.1:8000/customers/1/status" \
       -H "Content-Type: application/json" \
       -d '{"status": "ACTIVE"}'
  ```

---

## 5. Instrucciones para Ejecución de Pruebas Unitarias
Con el entorno virtual activo, ejecute la suite de pruebas automatizadas mediante pytest asegurando la resolución del PYTHONPATH:
```bash
PYTHONPATH=. venv/bin/pytest tests/unit_tests.py
```

> **⚠️ Nota Importante sobre Conflictos de Duplicidad en la Base de Datos:**
> Como las pruebas unitarias e integración se conectan directamente a la base de datos PostgreSQL de desarrollo y realizan inserciones reales (por ejemplo, con correos como `johndoe@example.com` o `alice@example.com`), si ejecutas las pruebas varias veces sin limpiar la tabla, obtendrás un error `400 Bad Request` debido a la restricción de unicidad del campo `email`. 
> 
> Te invitamos encarecidamente a **truncar (limpiar) la tabla de clientes** antes de volver a ejecutar las pruebas. Puedes hacerlo rápidamente con el siguiente comando:
```bash
PYTHONPATH=. venv/bin/python3 -c "from app.core.database import SessionLocal; from app.models.customer import CustomerModel; db = SessionLocal(); db.query(CustomerModel).delete(); db.commit()"
```
> O directamente desde tu cliente SQL:
```
TRUNCATE table public.clientes;
```


### Desglose detallado del comando de pruebas:
* **`PYTHONPATH=.`**: Variable de entorno temporal que le indica a Python que agregue el directorio actual (`.`, la raíz del proyecto) al `sys.path`. Esto es fundamental para que el intérprete pueda ubicar y resolver correctamente las importaciones absolutas de los módulos internos (por ejemplo, `from app.main import app`) sin arrojar un error de módulo no encontrado (`ModuleNotFoundError`).
* **`venv/bin/pytest`**: Ruta exacta al ejecutable del framework de pruebas `pytest` instalado dentro del entorno virtual local (`venv`). Garantiza que se utilicen las dependencias aisladas del proyecto.
* **`tests/unit_tests.py`**: Ruta específica del archivo que contiene la suite de pruebas automatizadas que Pytest debe recopilar y ejecutar.



