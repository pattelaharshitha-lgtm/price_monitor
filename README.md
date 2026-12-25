# Competitor Price Monitor Agent

A lightweight AI agent that monitors competitor product URLs, tracks price changes in SQLite, generates concise AI summaries with Gemini, and sends instant background email alerts via Gmail SMTP.

## Features
- **Live E-Commerce Scraping:** Supports real D2C/Shopify stores via JSON-LD, OpenGraph metadata, and regex fallback (`scraper.py`).
- **Price History Tracking:** Stores product snapshots, check counts, and timestamps in SQLite (`prices.db`).
- **AI Change Summaries:** Uses the Gemini API to explain price shifts and suggest quick actions (`agent.py`).
- **Non-Blocking Email Alerts:** Uses FastAPI `BackgroundTasks` and Gmail SMTP to deliver alerts without slowing down the UI (`mailer.py`).
- **Clean Web Interface:** Simple single-page UI built with FastAPI and vanilla HTML/CSS/JS (`index.html`).

## Setup

1. **Install dependencies**
   ```bash
   pip install fastapi uvicorn requests beautifulsoup4 python-dotenv google-genai