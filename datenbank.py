"""
Datenbankmodul für den Asset Tracker Bot.
Enthält Datenbankmodelle und Hilfsfunktionen.
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from konfiguration import DATENBANK_URL, logger

# Erstelle die Datenbank-Engine
engine = create_engine(DATENBANK_URL)
SitzungLokal = sessionmaker(bind=engine)
Basis = declarative_base()

# Modell: Preisverlauf
class PreisVerlauf(Basis):
    __tablename__ = "preis_verlauf"
    
    id = Column(Integer, primary_key=True, index=True)
    asset_name = Column(String, nullable=False)
    preis = Column(Float, nullable=False)
    zeitstempel = Column(DateTime, default=datetime.utcnow)

# Modell: Benachrichtigungen der Benutzer
class Benachrichtigung(Basis):
    __tablename__ = "benachrichtigungen"
    
    id = Column(Integer, primary_key=True, index=True)
    benutzer_id = Column(Integer, nullable=False)
    asset_name = Column(String, nullable=False)
    zielpreis = Column(Float, nullable=False)
    richtung = Column(String, default="ueber")  # ueber oder unter
    ist_aktiv = Column(Boolean, default=True)

# Erstelle alle Tabellen
def initialisiere_db():
    Basis.metadata.create_all(bind=engine)
    logger.info("Datenbank wurde initialisiert")

# Hole eine Datenbank-Sitzung
def hole_db():
    db = SitzungLokal()
    try:
        yield db
    finally:
        db.close()