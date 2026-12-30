import os
from datetime import datetime, timezone
from sqlalchemy import JSON, ForeignKey, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

URL = os.getenv("DATABASE_URL", "sqlite:///cardiolens.db").replace(
    "postgresql://", "postgresql+psycopg://")
args = {"check_same_thread": False} if URL.startswith("sqlite") else {}
engine = create_engine(URL, pool_pre_ping=True, connect_args=args)

def now():
    return datetime.now(timezone.utc)

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True)
    password: Mapped[str] = mapped_column(String(100))

class Record(Base):
    __tablename__ = "records"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    kind: Mapped[str] = mapped_column(String(10))
    output: Mapped[dict] = mapped_column(JSON)
    created: Mapped[datetime] = mapped_column(default=now)

def get_db():
    with Session(engine) as session:
        yield session