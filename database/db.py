from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from database.models import Base, Category
import config

# Database engine
engine = create_engine(config.DATABASE_URL, echo=False)
Session = scoped_session(sessionmaker(bind=engine))

def init_db():
    """Veritabanını ve tabloları oluştur"""
    Base.metadata.create_all(engine)

    # Kategorileri oluştur
    session = Session()
    try:
        for category_name in config.CATEGORIES:
            existing = session.query(Category).filter_by(name=category_name).first()
            if not existing:
                category = Category(name=category_name)
                session.add(category)
        session.commit()
        print("✓ Veritabanı başarıyla oluşturuldu")
    except Exception as e:
        session.rollback()
        print(f"✗ Veritabanı hatası: {e}")
    finally:
        session.close()

def get_session():
    """Yeni bir database session döndür"""
    return Session()

def close_session(session):
    """Session'ı kapat"""
    session.close()
