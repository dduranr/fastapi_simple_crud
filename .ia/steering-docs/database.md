# Gestión de Base de Datos (database.md)

## Objetivo
Configuración y reglas de buenas prácticas para la interacción con la base de datos mediante SQLAlchemy y migraciones con Alembic.

## Conexión y Sesiones
* Utilizar `SessionLocal` o dependencias de FastAPI (`Depends(get_db)`) para la inyección de sesiones de SQLAlchemy de manera segura y garantizando el cierre correcto de la conexión.
* Gestionar transacciones explícitamente (`db.commit()`, `db.rollback()`, `db.refresh()`).

## Reglas de Interacción
* **Integridad:** Respetar las restricciones de claves foráneas, índices y tipos de datos definidos en los modelos SQLAlchemy.
* **Seguridad:** Evitar consultas SQL crudas (`text()`) a menos que sea estrictamente necesario y seguro contra inyecciones SQL.
* **Migraciones:** Utilizar Alembic para cualquier cambio en el esquema de la base de datos. No modificar la BD directamente sin versionar la migración.
