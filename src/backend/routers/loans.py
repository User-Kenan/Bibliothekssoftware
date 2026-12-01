from fastapi import APIRouter, Depends, HTTPException
from fastapi_restful.cbv import cbv
from sqlalchemy import Integer, DateTime
from sqlalchemy.orm import Session
from backend.database import get_db
from pydantic import BaseModel
import models

router = APIRouter(prefix="/loans", tags=["loans"])

class LoansCreate(BaseModel):
    loanID = Integer
    bookID = Integer
    userID = Integer
    borrowedAt = DateTime
    dueDate = DateTime
    returnedAt = DateTime
    status = str

class LoanResponse(LoansCreate):
    loanID: int

    class Config:
        from_attributes = True

@cbv(router)
class LoanAPI:

    db: Session = Depends(get_db)

    def get_or_404(self, loanID: int):
        loan = self.db.query(models.DBLoan).filter(
            models.DBLoan.bet_id == loanID
        ).first()

        if loan is None:
            raise HTTPException(status_code=404, detail="Ausleihe wurde nicht identifiziert")

        return loan

    @router.post("/", response_model=LoanResponse)
    def create_loan(self, loan: LoansCreate):
        db_loan = models.DBLoan(
            loanid = loan.loanID,
            bookid = loan.bookID,
            userid = loan.userID,
            borrowedat = loan.borrowedAt,
            duedata = loan.dueDate,
            returnedAT = loan.returnedAt,
            status = loan.status,

        )

        self.db.add(db_loan)
        self.db.commit()
        self.db.refresh(db_loan)

        return db_loan

    @router.put("/{loan_id}", response_model=LoanResponse)
    def update_loan(self, loanID: int, loan: LoansCreate):
        db_loan = self.get_or_404(loanID)

        db_loan.status = loan.status
        db_loan.bookID = loan.bookID
        db_loan.userID = loan.userID
        db_loan.borrowedAt = loan.borrowedAt
        db_loan.dueDate = loan.dueDate
        db_loan.returnedAt = loan.returnedAt
        db_loan.status = loan.status


        self.db.commit()
        self.db.refresh(db_loan)

        return db_loan