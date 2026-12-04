from fastapi import APIRouter, Depends, HTTPException
from fastapi_restful.cbv import cbv
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session
from backend.database import get_db
from backend import models

router = APIRouter(prefix="/books", tags=["books"])


class BooksCreate(BaseModel):
    id: int | None = None
    isbn: str | None = None
    title: str = Field(min_length=1)
    author: str
    publisher: str | None = None
    publishedYear: int | None = None

    @field_validator("isbn")
    @classmethod
    def validate_isbn(cls, value):
        if value is not None and len(value) not in (10, 13):
            raise ValueError("ISBN muss 10 oder 13 Zeichen haben")
        return value


class BookResponse(BooksCreate):
    id: int
    is_available: bool

    class Config:
        from_attributes = True


@cbv(router)
class BookAPI:

    db: Session = Depends(get_db)

    def get_or_404(self, bookID: int):
        book = self.db.query(models.DBBooks).filter(models.DBBooks.id == bookID).first()

        if book is None:
            raise HTTPException(status_code=404,detail="Buch wurde nicht gefunden")

        return book

    # Lise Aller Bücher
    @router.get("/", response_model=list[BookResponse])
    def get_all_books(self, q: str | None = None):
        query = self.db.query(models.DBBooks)

        # Wenn man ein Suchbergriiff eingibt:
        if q:
            query = query.filter(
                models.DBBooks.title.ilike(f"%{q}%") |
                models.DBBooks.author.ilike(f"%{q}%") |
                models.DBBooks.isbn.ilike(f"%{q}%")
            )

        return query.all()

    # Einzelnes Buch ausgeben
    @router.get("/{bookID}", response_model=BookResponse)
    def get_book(self, bookID: int):
        return self.get_or_404(bookID)

    # Neues Buch anlegen
    @router.post("/", response_model=BookResponse, status_code=201)
    def create_book(self, book: BooksCreate):

        if book.id is not None:
            raise HTTPException(status_code=400, detail="ID darf nicht vom Client gesetzt werden")

        db_book = models.DBBooks(
            isbn=book.isbn,
            title=book.title,
            author=book.author,
            publisher=book.publisher,
            publishedYear=book.publishedYear
        )

        self.db.add(db_book)
        self.db.commit()
        self.db.refresh(db_book)

        return db_book


    # Buch aktulisieren
    @router.put("/{bookID}", response_model=BookResponse)
    def update_book(self, bookID: int, book: BooksCreate):
        db_book = self.get_or_404(bookID)

        db_book.title = book.title
        db_book.author = book.author
        db_book.isbn = book.isbn
        db_book.publisher = book.publisher
        db_book.publishedYear = book.publishedYear

        self.db.commit()
        self.db.refresh(db_book)

        return db_book

    # Buch anhand ID loeschen
    @router.delete("/{bookID}", status_code=204)
    def delete_book(self, bookID: int):
        db_book = self.get_or_404(bookID)

        if not db_book.is_available:
            raise HTTPException(status_code=409, detail="Buch ist aktuell schon verliehen")

        self.db.delete(db_book)
        self.db.commit()