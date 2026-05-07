from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import Column, Integer, String

DATABASE_URL = "sqlite:///./verdictlens.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

# -----------------------------------
# PDF TABLE
# -----------------------------------

class UploadedPDF(Base):

    __tablename__ = "uploaded_pdfs"

    id = Column(Integer, primary_key=True, index=True)

    filename = Column(String)

    language = Column(String)

    filepath = Column(String)

    extraction_data = Column(String, nullable=True)

# -----------------------------------

Base.metadata.create_all(bind=engine)