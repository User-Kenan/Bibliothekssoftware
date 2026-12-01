from fastapi import APIRouter, Depends, HTTPException
from fastapi_restful.cbv import cbv
from sqlalchemy import Integer, DateTime
from sqlalchemy.orm import Session
from database import get_db
from pydantic import BaseModel
import models

router = APIRouter(prefix="/books", tags=["books"])

class BooksCreate(BaseModel):
    BookID = Integer
    isbn = str
    title = str
    author = str
    publisher = str
    publishedYear = DateTime

class BookResponse(BooksCreate):
    BookID: int

    class Config:
        from_attributes = True

@cbv(router)
class BookAPI:

    db: Session = Depends(get_db)

    def get_or_404(self, bookID: int):
        book = self.db.query(models.DBBooks).filter(
            models.DBBooks.bookID == bookID
        ).first()

        if book is None:
            raise HTTPException(status_code=404, detail="Buch wurde nicht gefunden")

        return book

    @router.get("/", response_model=list[BookResponse])
    def get_all_bets(self):
        return self.db.query(models.DBBooks).all()

    @router.get("/{bookID}", response_model=BookResponse)
    def get_bet(self, bookID: int):
        return self.get_or_404(bookID)

    @router.post("/", response_model=BookResponse)
    def create_bet(self, bet: BooksCreate):
        db_book = models.DBBook(
            bookID=bet.bookID,
            isbn=bet.isbn,
            title=bet.title,
            author = bet.author,
            publisher = bet.publisher,
            publishedYear = bet.publishedYear
        )

        self.db.add(db_book)
        self.db.commit()
        self.db.refresh(db_book)

        return db_book

    @router.delete("/{loanID}")
    def delete_bet(self, loanID: int):
        db_loan = self.get_or_404(loanID)

        self.db.delete(db_loan)
        self.db.commit()

        return {"message": "Wette gelöscht"}





