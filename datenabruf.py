"""
Modul zum Abrufen von Finanzdaten über Yahoo Finance API.
Speichert die Preise in der Datenbank.
"""
import yfinance as yf
from datetime import datetime
from sqlalchemy.orm import Session
from datenbank import PreisVerlauf, SitzungLokal
from konfiguration import logger

# Beliebte Ticker zur Überwachung
ASSETS = {
    "BTC": "BTC-USD",
    "ETH": "ETH-USD",
    "AAPL": "AAPL",
    "TSLA": "TSLA",
    "NVDA": "NVDA",
    "GOLD": "GLD",
    "S&P500": "^GSPC"
}

def preis_abrufen(ticker: str) -> float:
    """Ruft den aktuellen Preis eines Assets über Yahoo Finance ab"""
    try:
        aktie = yf.Ticker(ticker)
        daten = aktie.history(period="1d")
        if not daten.empty:
            # WICHTIG: Konvertiere zu normalem Python float
            preis = float(daten['Close'].iloc[-1])
            return round(preis, 2)
        return None
    except Exception as e:
        logger.error(f"Fehler beim Abrufen des Preises für {ticker}: {e}")
        return None

def preise_abrufen_und_speichern():
    """Ruft Preise aller Assets ab und speichert sie in der Datenbank"""
    db = SitzungLokal()
    try:
        for name, ticker in ASSETS.items():
            preis = preis_abrufen(ticker)
            if preis:
                # Konvertiere explizit zu float
                preis_float = float(preis)
                eintrag = PreisVerlauf(
                    asset_name=str(name),  # Stelle sicher, dass es ein String ist
                    preis=preis_float,
                    zeitstempel=datetime.utcnow()
                )
                db.add(eintrag)
                logger.info(f"Gespeichert: {name} = ${preis_float}")
            else:
                logger.warning(f"Kein Preis für {name} ({ticker}) erhalten")
        db.commit()
        logger.info("Alle Preise erfolgreich gespeichert")
    except Exception as e:
        logger.error(f"Fehler beim Speichern der Preise: {e}")
        db.rollback()
    finally:
        db.close()

def aktueller_preis(asset_name: str) -> float:
    """Holt den letzten Preis aus der Datenbank"""
    db = SitzungLokal()
    try:
        # Debug: Zeige den Suchbegriff
        suchbegriff = asset_name.upper()
        logger.info(f"Suche nach Asset: '{suchbegriff}'")
        
        # Zeige alle vorhandenen Assets in der DB
        alle_assets = db.query(PreisVerlauf.asset_name).distinct().all()
        logger.info(f"Assets in der DB: {[a[0] for a in alle_assets]}")
        
        ergebnis = db.query(PreisVerlauf)\
            .filter(PreisVerlauf.asset_name == suchbegriff)\
            .order_by(PreisVerlauf.zeitstempel.desc())\
            .first()
        
        if ergebnis:
            logger.info(f"Gefunden: {ergebnis.asset_name} = ${ergebnis.preis}")
            return float(ergebnis.preis)
        else:
            logger.warning(f"Kein Eintrag für '{suchbegriff}' gefunden")
            return None
    except Exception as e:
        logger.error(f"Fehler beim Abrufen des Preises: {e}")
        return None
    finally:
        db.close()