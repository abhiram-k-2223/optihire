from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from database.models import Base
from config import Config

# Database engine and session
engine = None
Session = None

def init_db(app=None):
    """Initialize database connection."""
    global engine, Session
    
    if app:
        database_url = app.config['SQLALCHEMY_DATABASE_URI']
    else:
        database_url = Config.SQLALCHEMY_DATABASE_URI
    
    engine = create_engine(
        database_url,
        echo=Config.SQLALCHEMY_ECHO,
        pool_pre_ping=True,
        pool_recycle=3600
    )
    
    Session = scoped_session(sessionmaker(bind=engine))
    
    return engine

def create_tables():
    """Create all database tables."""
    Base.metadata.create_all(engine)
    print("✓ Database tables created successfully")

def drop_tables():
    """Drop all database tables."""
    Base.metadata.drop_all(engine)
    print("✓ Database tables dropped successfully")

def get_session():
    """Get database session."""
    if Session is None:
        raise Exception("Database not initialized. Call init_db() first.")
    return Session()

def close_session(session):
    """Close database session."""
    session.close()
