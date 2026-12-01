from database import Base
from sqlalchemy import Column, Integer, String, Double, ForeignKey, Boolean, DateTime
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

jetzt_utc = datetime.now(timezone.utc)
jetzt_lokal = datetime.now(ZoneInfo("Europe/Vienna"))

class DBBooks(Base):
    __tablename__ = "books"

    bookID = Column(Integer, primary_key=True, index=True)
    isbn = Column(String, unique=True, index=True, nullable=False)
    title = Column(String, nullable=False, index=True)
    author = Column(String, nullable=False, index=True)
    publisher = Column(String, nullable=True)
    publishedYear = Column(Integer, nullable=True)


class DBLoan(Base):
    __tablename__ = "loans"

    loanID = Column(Integer, primary_key=True, index=True)
    bookID = Column(Integer, ForeignKey("books.bookID"), nullable=False, index=True)
    userID = Column(Integer, ForeignKey("users.userID"), nullable=False, index=True)
    borrowedAt = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    dueDate = Column(DateTime, nullable=False)
    returnedAt = Column(DateTime, nullable=True)
    status = Column(String, default="borrowed", nullable=False, index=True)

