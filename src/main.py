import uvicorn
from fastapi import FastAPI
from backend import models
from backend.database import engine
from backend.routers import books, loans

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Bibliothek API",
    version="1.0.0"
)

app.include_router(books.router)
app.include_router(loans.router)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)