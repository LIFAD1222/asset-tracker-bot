# Smart Asset Tracker & Analyse Bot 🤖📊

Ein asynchroner Telegram-Bot zur Echtzeit-Überwachung von Finanzanlagen, entwickelt als Praxisprojekt für den IT-Quereinstieg.

## 🚀 Funktionen

- **Echtzeit-Preisabfrage** für Kryptowährungen und Aktien (BTC, ETH, AAPL, TSLA, NVDA, GOLD, S&P500)
- **7-Tage-Preisdiagramme** generiert mit Matplotlib
- **Preisalarme** — Benachrichtigungen bei Erreichen von Zielpreisen
- **24h-Analyse** — Automatische Berechnung von Preisänderungen
- **Hintergrunddatensammlung** alle 15 Minuten über Yahoo Finance API
- **Docker-Containerisierung** für portables Deployment

## 🛠 Tech Stack

- **Python 3.11+** mit asyncio
- **Aiogram 3** — asynchrones Telegram-Bot-Framework
- **PostgreSQL 15** — relationale Datenbank
- **SQLAlchemy** — ORM für Datenbankoperationen
- **Yahoo Finance (yfinance)** — Finanzdaten-API
- **Pandas & Matplotlib** — Datenanalyse und Visualisierung
- **APScheduler** — Cron-ähnliche Hintergrundjobs
- **Docker & Docker Compose** — Containerisierung

## 📦 Installation

### Voraussetzungen
- Python 3.11+
- Docker Desktop
- Telegram Bot Token (von @BotFather)

### Schnellstart

1. **Repository klonen:**
```bash
git clone https://github.com/LIFAD1222/asset-tracker-bot.git
cd asset-tracker-bot