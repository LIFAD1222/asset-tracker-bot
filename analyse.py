"""
Analytik-Modul für den Asset Tracker Bot.
Berechnet Preisänderungen und erstellt Diagramme.
"""
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Wichtig für den Betrieb ohne Display
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
from io import BytesIO
from datenbank import PreisVerlauf, SitzungLokal
from konfiguration import logger

# Schriftart-Konfiguration
plt.rcParams['font.family'] = 'DejaVu Sans'

def berechne_24h_aenderung(asset_name: str) -> dict:
    """Berechnet die Preisänderung über 24 Stunden"""
    db = SitzungLokal()
    try:
        jetzt = datetime.utcnow()
        vor_24h = jetzt - timedelta(hours=24)
        
        # Letzter Preis
        aktuell = db.query(PreisVerlauf)\
            .filter(PreisVerlauf.asset_name == asset_name.upper())\
            .order_by(PreisVerlauf.zeitstempel.desc())\
            .first()
        
        # Preis vor 24 Stunden
        alt = db.query(PreisVerlauf)\
            .filter(PreisVerlauf.asset_name == asset_name.upper())\
            .filter(PreisVerlauf.zeitstempel <= vor_24h)\
            .order_by(PreisVerlauf.zeitstempel.desc())\
            .first()
        
        if aktuell and alt:
            aenderung = aktuell.preis - alt.preis
            aenderung_prozent = (aenderung / alt.preis) * 100
            return {
                "aktueller_preis": aktuell.preis,
                "alter_preis": alt.preis,
                "aenderung": round(aenderung, 2),
                "aenderung_prozent": round(aenderung_prozent, 2),
                "trend": "🟢" if aenderung > 0 else "🔴"
            }
        return None
    finally:
        db.close()

def erstelle_diagramm(asset_name: str) -> BytesIO:
    """Erstellt ein Preisdiagramm für die letzten 7 Tage"""
    db = SitzungLokal()
    try:
        vor_7_tagen = datetime.utcnow() - timedelta(days=7)
        
        daten = db.query(PreisVerlauf)\
            .filter(PreisVerlauf.asset_name == asset_name.upper())\
            .filter(PreisVerlauf.zeitstempel >= vor_7_tagen)\
            .order_by(PreisVerlauf.zeitstempel.asc())\
            .all()
        
        if not daten:
            return None
        
        # In DataFrame umwandeln
        df = pd.DataFrame([{
            'zeitstempel': d.zeitstempel,
            'preis': d.preis
        } for d in daten])
        
        # Erstelle das Diagramm
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Bestimme die Linienfarbe
        farbe = '#00ff00' if df['preis'].iloc[-1] >= df['preis'].iloc[0] else '#ff3333'
        
        ax.plot(df['zeitstempel'], df['preis'], color=farbe, linewidth=2)
        ax.fill_between(df['zeitstempel'], df['preis'], alpha=0.1, color=farbe)
        
        # Achsen formatieren
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%d.%m %H:%M'))
        ax.xaxis.set_major_locator(mdates.HourLocator(interval=12))
        plt.xticks(rotation=45)
        
        # Gitter
        ax.grid(True, alpha=0.3, linestyle='--')
        
        # Titel und Beschriftungen
        ax.set_title(f'{asset_name.upper()} - 7-Tage-Preisdiagramm', fontsize=14, fontweight='bold')
        ax.set_ylabel('Preis (USD)', fontsize=12)
        
        # Aktueller Preis im Diagramm
        aktueller_preis = df['preis'].iloc[-1]
        ax.axhline(y=aktueller_preis, color='gray', linestyle=':', alpha=0.5)
        ax.annotate(f'${aktueller_preis:.2f}', 
                    xy=(df['zeitstempel'].iloc[-1], aktueller_preis),
                    xytext=(10, 10), textcoords='offset points',
                    fontsize=10, fontweight='bold')
        
        plt.tight_layout()
        
        # Speichere in Puffer
        puffer = BytesIO()
        plt.savefig(puffer, format='png', dpi=100, bbox_inches='tight')
        puffer.seek(0)
        plt.close()
        
        return puffer
    except Exception as e:
        logger.error(f"Fehler bei der Diagrammerstellung: {e}")
        return None
    finally:
        db.close()