# Flujos de Trabajo (workflows.md)

## Objetivo
Instrucciones operativas para la gestión del entorno de desarrollo, ejecución de pruebas y despliegue.

## Arranque del Entorno de Desarrollo
1. Activar el entorno virtual:
   ```bash
   source venv/bin/activate
   ```
2. Ejecutar la aplicación con Uvicorn (modo recarga automática):
   ```bash
   uvicorn app.main:app --reload
   ```

## Ejecución de Pruebas
* Ejecutar la suite de pruebas con pytest:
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
