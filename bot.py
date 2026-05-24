"""
Hauptmodul des Smart Asset Tracker & Analytics Bots.
Verarbeitet Telegram-Befehle und steuert alle Komponenten.
"""
import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import BufferedInputFile
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from datenbank import initialisiere_db, SitzungLokal, Benachrichtigung
from datenabruf import preise_abrufen_und_speichern, aktueller_preis, ASSETS
from analyse import berechne_24h_aenderung, erstelle_diagramm
from konfiguration import BOT_TOKEN, logger

# Initialisiere Bot und Dispatcher
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
scheduler = AsyncIOScheduler()

# === Befehlshandler ===

@dp.message(Command("start"))
async def befehl_start(nachricht: types.Message):
    """Begrüßungsnachricht"""
    asset_liste = ", ".join(ASSETS.keys())
    text = (
        f"🚀 <b>Smart Asset Tracker &amp; Analyse Bot</b>\n\n"
        f"Ich verfolge Vermögenspreise in Echtzeit!\n\n"
        f"📊 <b>Verfügbare Assets:</b> {asset_liste}\n\n"
        f"<b>Befehle:</b>\n"
        f"/preis <code>[Asset]</code> — Aktueller Preis und 24h-Änderung\n"
        f"/diagramm <code>[Asset]</code> — 7-Tage-Diagramm\n"
        f"/benachrichtigung <code>[Asset] [Preis] [ueber/unter]</code> — Preisalarm setzen\n"
        f"/meine_alarme — Deine aktiven Benachrichtigungen\n"
        f"/hilfe — Hilfe\n\n"
        f"<b>Beispiel:</b> <code>/preis BTC</code>"
    )
    await nachricht.answer(text, parse_mode="HTML")

@dp.message(Command("hilfe"))
async def befehl_hilfe(nachricht: types.Message):
    """Hilfe-Nachricht"""
    text = (
        f"❓ <b>Hilfe</b>\n\n"
        f"Der Bot sammelt automatisch alle 15 Minuten Preisdaten.\n\n"
        f"<b>Verfügbare Befehle:</b>\n"
        f"• /preis BTC — Aktueller Bitcoin-Preis\n"
        f"• /diagramm ETH — Ethereum-Diagramm für eine Woche\n"
        f"• /benachrichtigung BTC 50000 ueber — Alarm wenn BTC &gt; 50.000 $\n"
        f"• /benachrichtigung BTC 30000 unter — Alarm wenn BTC &lt; 30.000 $\n"
        f"• /meine_alarme — Liste deiner Benachrichtigungen\n\n"
        f"<b>Unterstützte Assets:</b> BTC, ETH, AAPL, TSLA, NVDA, GOLD, S&amp;P500"
    )
    await nachricht.answer(text, parse_mode="HTML")

@dp.message(Command("preis"))
async def befehl_preis(nachricht: types.Message):
    """Zeigt aktuellen Preis und 24h-Änderung"""
    args = nachricht.text.split()
    
    if len(args) < 2:
        await nachricht.answer(
            "⚠️ Bitte gib ein Asset an. Beispiel: <code>/preis BTC</code>",
            parse_mode="HTML"
        )
        return
    
    asset = args[1].upper()
    
    if asset not in ASSETS:
        verfuegbar = ", ".join(ASSETS.keys())
        await nachricht.answer(f"❌ Asset nicht gefunden. Verfügbar: {verfuegbar}")
        return
    
    # Sende Ladestatus
    lade_nachricht = await nachricht.answer(f"🔍 Rufe Daten für {asset} ab...")
    
    # Hole aktuellen Preis
    preis = aktueller_preis(asset)
    
    # Hole 24h-Änderung (kann None sein, wenn < 24h Daten)
    analyse = berechne_24h_aenderung(asset)
    
    if preis:
        if analyse:
            # Vollständige Daten: Preis + 24h-Änderung
            trend = analyse['trend']
            aenderung = analyse['aenderung']
            aenderung_prozent = analyse['aenderung_prozent']
            
            text = (
                f"{trend} <b>{asset}</b>\n\n"
                f"💰 <b>Aktueller Preis:</b> ${preis:,.2f}\n"
                f"📊 <b>24h-Änderung:</b> {aenderung:+,.2f} ({aenderung_prozent:+.2f}%)\n\n"
                f"🕐 <b>Aktualisiert:</b> gerade eben"
            )
        else:
            # Nur Preis, 24h-Daten noch nicht verfügbar
            text = (
                f"📊 <b>{asset}</b>\n\n"
                f"💰 <b>Aktueller Preis:</b> ${preis:,.2f}\n\n"
                f"⚠️ <i>24h-Änderung noch nicht verfügbar</i>\n"
                f"<i>Der Bot sammelt noch Daten. Bitte habe etwas Geduld.</i>\n\n"
                f"🕐 <b>Aktualisiert:</b> gerade eben"
            )
        
        await lade_nachricht.edit_text(text, parse_mode="HTML")
    else:
        await lade_nachricht.edit_text(
            f"❌ Keine Daten für {asset} verfügbar. Versuche es später erneut."
        )

@dp.message(Command("diagramm"))
async def befehl_diagramm(nachricht: types.Message):
    """Sendet ein 7-Tage-Diagramm"""
    args = nachricht.text.split()
    
    if len(args) < 2:
        await nachricht.answer(
            "⚠️ Bitte gib ein Asset an. Beispiel: <code>/diagramm BTC</code>",
            parse_mode="HTML"
        )
        return
    
    asset = args[1].upper()
    
    if asset not in ASSETS:
        verfuegbar = ", ".join(ASSETS.keys())
        await nachricht.answer(f"❌ Asset nicht gefunden. Verfügbar: {verfuegbar}")
        return
    
    lade_nachricht = await nachricht.answer(f"📈 Erstelle Diagramm für {asset}...")
    
    # Erstelle Diagramm
    diagramm_puffer = erstelle_diagramm(asset)
    
    if diagramm_puffer:
        # Sende Foto
        foto = BufferedInputFile(diagramm_puffer.read(), filename=f"{asset}_diagramm.png")
        await nachricht.answer_photo(
            foto,
            caption=f"📊 {asset} — Preisdiagramm der letzten 7 Tage"
        )
        await lade_nachricht.delete()
    else:
        await lade_nachricht.edit_text(
            f"❌ Nicht genügend Daten für ein Diagramm von {asset}. "
            f"Es werden mindestens 7 Tage Datensammlung benötigt."
        )

@dp.message(Command("benachrichtigung"))
async def befehl_benachrichtigung(nachricht: types.Message):
    """Setzt einen Preisalarm"""
    args = nachricht.text.split()
    
    if len(args) < 4:
        await nachricht.answer(
            "⚠️ Format: <code>/benachrichtigung [Asset] [Preis] [ueber/unter]</code>\n"
            "Beispiel: <code>/benachrichtigung BTC 50000 ueber</code>",
            parse_mode="HTML"
        )
        return
    
    asset = args[1].upper()
    try:
        preis = float(args[2])
    except ValueError:
        await nachricht.answer("❌ Ungültiges Preisformat. Bitte verwende eine Zahl.")
        return
    
    richtung = args[3].lower()
    if richtung not in ["ueber", "unter"]:
        await nachricht.answer("❌ Die Richtung muss 'ueber' oder 'unter' sein.")
        return
    
    if asset not in ASSETS:
        verfuegbar = ", ".join(ASSETS.keys())
        await nachricht.answer(f"❌ Asset nicht gefunden. Verfügbar: {verfuegbar}")
        return
    
    # Speichere Benachrichtigung in der Datenbank
    db = SitzungLokal()
    try:
        benachrichtigung = Benachrichtigung(
            benutzer_id=nachricht.from_user.id,
            asset_name=asset,
            zielpreis=preis,
            richtung=richtung
        )
        db.add(benachrichtigung)
        db.commit()
        
        richtung_text = "über" if richtung == "ueber" else "unter"
        await nachricht.answer(
            f"✅ Benachrichtigung eingerichtet!\n"
            f"Ich melde mich, wenn <b>{asset}</b> {richtung_text} <b>${preis:,.2f}</b> liegt.",
            parse_mode="HTML"
        )
        logger.info(f"Neue Benachrichtigung: benutzer={nachricht.from_user.id}, {asset} {richtung} ${preis}")
    finally:
        db.close()

@dp.message(Command("meine_alarme"))
async def befehl_meine_alarme(nachricht: types.Message):
    """Zeigt aktive Benachrichtigungen des Benutzers"""
    db = SitzungLokal()
    try:
        benachrichtigungen = db.query(Benachrichtigung)\
            .filter(Benachrichtigung.benutzer_id == nachricht.from_user.id)\
            .filter(Benachrichtigung.ist_aktiv == True)\
            .all()
        
        if not benachrichtigungen:
            await nachricht.answer(
                "Du hast keine aktiven Benachrichtigungen. "
                "Erstelle eine mit /benachrichtigung"
            )
            return
        
        text = "🔔 <b>Deine aktiven Benachrichtigungen:</b>\n\n"
        for i, ben in enumerate(benachrichtigungen, 1):
            richtung_text = "über" if ben.richtung == "ueber" else "unter"
            text += f"{i}. {ben.asset_name} {richtung_text} ${ben.zielpreis:,.2f}\n"
        
        await nachricht.answer(text, parse_mode="HTML")
    finally:
        db.close()

# === Hintergrundaufgabe zur Überprüfung von Benachrichtigungen ===

async def pruefe_benachrichtigungen():
    """Überprüft alle Benachrichtigungen und sendet Alarme"""
    db = SitzungLokal()
    try:
        benachrichtigungen = db.query(Benachrichtigung).filter(Benachrichtigung.ist_aktiv == True).all()
        
        for ben in benachrichtigungen:
            preis = aktueller_preis(ben.asset_name)
            
            if preis:
                ausgeloest = False
                
                if ben.richtung == "ueber" and preis >= ben.zielpreis:
                    ausgeloest = True
                    text = (
                        f"🚀 <b>{ben.asset_name}</b> ist auf ${preis:,.2f} gestiegen!\n"
                        f"Ziel: ${ben.zielpreis:,.2f}"
                    )
                elif ben.richtung == "unter" and preis <= ben.zielpreis:
                    ausgeloest = True
                    text = (
                        f"📉 <b>{ben.asset_name}</b> ist auf ${preis:,.2f} gefallen!\n"
                        f"Ziel: ${ben.zielpreis:,.2f}"
                    )
                
                if ausgeloest:
                    await bot.send_message(ben.benutzer_id, text, parse_mode="HTML")
                    ben.ist_aktiv = False  # Deaktiviere nach Auslösung
                    logger.info(f"Benachrichtigung ausgelöst: benutzer={ben.benutzer_id}, {ben.asset_name}")
        
        db.commit()
    except Exception as e:
        logger.error(f"Fehler bei der Überprüfung der Benachrichtigungen: {e}")
        db.rollback()
    finally:
        db.close()

# === Bot-Start ===

async def beim_start():
    """Aktionen beim Bot-Start"""
    logger.info("Initialisiere Datenbank...")
    initialisiere_db()
    
    # Starte Preissammlung alle 15 Minuten
    scheduler.add_job(preise_abrufen_und_speichern, 'interval', minutes=15, id='preise_sammeln')
    # Überprüfe Benachrichtigungen jede Minute
    scheduler.add_job(pruefe_benachrichtigungen, 'interval', minutes=1, id='benachrichtigungen_pruefen')
    scheduler.start()
    
    # Erste Preissammlung sofort beim Start
    logger.info("Erste Preissammlung...")
    preise_abrufen_und_speichern()
    
    logger.info("Bot gestartet und bereit!")

async def main():
    """Hauptfunktion"""
    await beim_start()
    
    # Starte Polling
    await dp.start_polling(bot)

if __name__ == "__main__":
    logger.info("Starte Smart Asset Tracker Bot...")
    asyncio.run(main())