import models
from fastapi import FastAPI

from backend.database import engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Tierheim API",
    version="1.0.0"
)