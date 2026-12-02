# Flujos de Trabajo (workflows.md)

## Objetivo
Instrucciones operativas para la gestión del entorno de desarrollo, ejecución de pruebas y despliegue.

## Estructura de Gobernanza
* **Nota importante:** Todos los archivos de reglas y gobernanza ubicados en `.clinerules/` son enlaces simbólicos que apuntan directamente a los archivos fuente correspondientes dentro de la carpeta `.ia/steering-docs/`. Por lo tanto, cualquier modificación en la gobernanza debe realizarse exclusivamente en los archivos fuente ubicados en `.ia/steering-docs/`.

## Arranque del Entorno de Desarrollo
1. Activar obligatoriamente el entorno virtual antes de ejecutar comandos de la aplicación o pruebas:
   ```bash
   source venv/bin/activate
   ```
2. Ejecutar la aplicación en modo desarrollo:
   ```bash
   fastapi dev app/main.py
   ```
   *(Alternativamente, se puede utilizar Uvicorn: `uvicorn app.main:app --reload`)*

## Ejecución de Pruebas
* Ejecutar la suite de pruebas con pytest (asegurando el entorno virtual activo):
   ```bash
   pytest
   ```

## Gestión de Migraciones (Alembic)
* Crear una nueva migración:
   ```bash
   alembic revision --autogenerate -m "descripción de la migración"
   ```
* Aplicar migraciones:
   ```bash
   alembic upgrade head
   ```


