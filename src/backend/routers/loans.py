from fastapi import APIRouter, Depends, HTTPException
from fastapi_restful.cbv import cbv
from sqlalchemy.orm import Session
from backend.database import get_db
from pydantic import BaseModel
from datetime import datetime, timezone
from backend import models

router = APIRouter(tags=["loans"])

class LoansCreate(BaseModel):
    book_id: int
    borrower: str
    dueDate: datetime | None = None

class LoanResponse(LoansCreate):
    id: int
    loan_date: datetime
    return_date: datetime | None = None
    status: str = "borrowed"

    class Config:
        from_attributes = True

@cbv(router)
class LoanAPI:

    db: Session = Depends(get_db)

    def get_or_404(self, loanID: int):
        loan = self.db.query(models.DBLoan).filter(models.DBLoan.id == loanID).first()

        if loan is None:
            raise HTTPException(status_code=404, detail="Ausleihe wurde nicht identifiziert")

        return loan

    # Buch ausliehen
    @router.post("/loans", response_model=LoanResponse, status_code=201)
    def create_loan(self, loan: LoansCreate):
        book = self.db.query(models.DBBooks).filter(models.DBBooks.id == loan.book_id).first()

        if book is None:
            raise HTTPException(status_code=404, detail="Buch wurde nicht gefunden")

        if not book.is_available:
            raise HTTPException(status_code=409, detail="Buch ist bereits ausgeliehen")

        db_loan = models.DBLoan(
            book_id=loan.book_id,
            borrower=loan.borrower,
            loan_date=datetime.now(timezone.utc),
            dueDate=loan.dueDate,
            status="borrowed"
        )

        book.is_available = False

        self.db.add(db_loan)
        self.db.commit()
        self.db.refresh(db_loan)

        return db_loan

    # Rueckgabe
    @router.post("/returns/{loan_id}", response_model=LoanResponse, status_code=200)
    def return_loan(self, loan_id: int):
        db_loan = self.get_or_404(loan_id)

        if db_loan.return_date is not None:
            raise HTTPException(status_code=409, detail="Buch bereits retourniert")

        book = self.db.query(models.DBBooks).filter(models.DBBooks.id == db_loan.book_id).first()

        if book is None:
            raise HTTPException(status_code=404, detail="Buch wurde nicht gefunden")

        db_loan.status = "returned"
        db_loan.return_date = datetime.now(timezone.utc)

        book.is_available = True

        self.db.commit()
        self.db.refresh(db_loan)

        return db_loan



    @router.patch("/{loanID}", response_model=LoanResponse)
    def update_loan(self, loanID: int):
        db_loan = self.get_or_404(loanID)

        db_loan.status = "returned"
        db_loan.returnedAt = datetime.now(timezone.utc)

        self.db.commit()
        self.db.refresh(db_loan)

        return db_loan