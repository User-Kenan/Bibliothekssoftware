from backend.database import Base
from sqlalchemy import Column, Integer, String, Double, ForeignKey, Boolean, DateTime
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

jetzt_utc = datetime.now(timezone.utc)
jetzt_lokal = datetime.now(ZoneInfo("Europe/Vienna"))

class DBUser(Base):
    __tablename__ = "users"

    userID = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)


class DBBooks(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    isbn = Column(String, unique=True, index=True, nullable=True)
    title = Column(String, nullable=False, index=True)
    author = Column(String, nullable=False, index=True)
    publisher = Column(String, nullable=True)
    publishedYear = Column(Integer, nullable=True)
    is_available = Column(Boolean, default=True, nullable=False)


class DBLoan(Base):
    __tablename__ = "loans"

    id = Column(Integer, primary_key=True, index=True)
    book_id = Column(Integer, ForeignKey("books.id"), nullable=False, index=True)
    borrower = Column(String, nullable=False)
    loan_date = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    dueDate = Column(DateTime, nullable=True)
    return_date = Column(DateTime, nullable=True)
    status = Column(String, default="borrowed", nullable=False, index=True)

