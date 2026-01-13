# Helper to init DB tables
from app.db.session import engine, Base
from app.models import models

def init_db():
    Base.metadata.create_all(bind=engine)
