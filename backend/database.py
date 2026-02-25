from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Database Configuration
# Format: mysql+pymysql://root:1234@localhost/ju_transport
SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:123456@localhost/ju_transport"

# Create the MySQL Engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    pool_recycle=3600,
    echo=False 
)

# Create a SessionLocal class for database operations
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for our models to inherit from
Base = declarative_base()

# Dependency to get the DB session for each request
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()