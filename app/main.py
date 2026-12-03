from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.endpoints.customer import router as customer_router
from app.api.v1.endpoints.health import router as health_router

app = FastAPI(
    title="FastAPI Simple CRUD",
    version="1.0.0",
)

# Configurar orígenes permitidos para CORS (y así permitir que el frontend pueda llamar los endpoints de esta API)
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(customer_router)
app.include_router(health_router)


@app.get("/")
def read_root():
    """Root endpoint to check API status."""
    return {"message": "Bienvenido a la API: FastAPI Simple CRUD"}


