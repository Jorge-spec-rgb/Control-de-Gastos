import os
from sqlalchemy import create_engine, Column, Integer, String, Float, Date, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import streamlit as st

DATABASE_URL = os.getenv('DATABASE_URL')

if not DATABASE_URL:
    st.error("❌ Error: DATABASE_URL no está configurada. Por favor configura la base de datos.")
    st.stop()

engine = create_engine(
    DATABASE_URL, 
    echo=False,
    pool_pre_ping=True,
    pool_recycle=300,
    connect_args={"sslmode": "require"} if "postgres" in DATABASE_URL else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Transaccion(Base):
    __tablename__ = 'transacciones'
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    fecha = Column(Date, nullable=False)
    tipo = Column(String, nullable=False)
    categoria = Column(String, nullable=False)
    monto = Column(Float, nullable=False)
    descripcion = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Presupuesto(Base):
    __tablename__ = 'presupuestos'
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    categoria = Column(String, nullable=False, unique=True)
    limite_mensual = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class Objetivo(Base):
    __tablename__ = 'objetivos'
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nombre = Column(String, nullable=False)
    monto_objetivo = Column(Float, nullable=False)
    monto_actual = Column(Float, default=0.0)
    fecha_limite = Column(Date, nullable=True)
    completado = Column(String, default='No')
    created_at = Column(DateTime, default=datetime.utcnow)

@st.cache_resource
def init_db():
    Base.metadata.create_all(bind=engine)
    return True

def get_db():
    db = SessionLocal()
    try:
        return db
    finally:
        pass

def close_db(db):
    db.close()
