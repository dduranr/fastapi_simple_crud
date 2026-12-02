from fastapi import FastAPI
from app.api.v1.endpoints.customer import router as customer_router
from app.api.v1.endpoints.health import router as health_router

app = FastAPI(
    title="FastAPI Simple CRUD",
    version="1.0.0",
)

app.include_router(customer_router)
app.include_router(health_router)


@app.get("/")
def read_root():
    """Root endpoint to check API status."""
    return {"message": "Bienvenido a la API: FastAPI Simple CRUD"}

