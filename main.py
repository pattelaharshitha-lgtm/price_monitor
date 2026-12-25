import sqlite3
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, BackgroundTasks
from fastapi.responses import FileResponse
from pydantic import BaseModel
from scraper import fetch_product
from agent import analyze_change
from mailer import send_alert

app = FastAPI(title="Competitor Price Monitor")
DB = "prices.db"

def init_db():
    with sqlite3.connect(DB) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS products (
                url TEXT PRIMARY KEY,
                title TEXT,
                last_price TEXT,
                checks INTEGER DEFAULT 1,
                last_checked TEXT
            )
        """)
        # Safe upgrade for existing prices.db
        cols = [r[1] for r in conn.execute("PRAGMA table_info(products)").fetchall()]
        if "checks" not in cols:
            conn.execute("ALTER TABLE products ADD COLUMN checks INTEGER DEFAULT 1")
        if "last_checked" not in cols:
            conn.execute("ALTER TABLE products ADD COLUMN last_checked TEXT")

init_db()

class CheckRequest(BaseModel):
    url: str
    email: Optional[str] = None

@app.get("/")
def home():
    return FileResponse("index.html")

@app.post("/check")
def check_price(req: CheckRequest, background_tasks: BackgroundTasks):
    title, new_price = fetch_product(req.url)
    now = datetime.now().strftime("%d %b %Y, %I:%M %p")

    with sqlite3.connect(DB) as conn:
        row = conn.execute(
            "SELECT last_price, checks FROM products WHERE url = ?", (req.url,)
        ).fetchone()

        if row is None:
            conn.execute(
                "INSERT INTO products (url, title, last_price, checks, last_checked) VALUES (?, ?, ?, 1, ?)",
                (req.url, title, new_price, now),
            )
            return {
                "status": "saved",
                "title": title,
                "price": new_price,
                "checks": 1,
                "last_checked": now,
                "message": "First snapshot saved. Check again later to detect changes.",
            }

        old_price, prev_checks = row[0], (row[1] or 1)
        checks = prev_checks + 1

        if old_price == new_price:
            conn.execute(
                "UPDATE products SET checks = ?, last_checked = ? WHERE url = ?",
                (checks, now, req.url),
            )
            return {
                "status": "unchanged",
                "title": title,
                "price": new_price,
                "checks": checks,
                "last_checked": now,
                "message": "No price change.",
            }

        conn.execute(
            "UPDATE products SET last_price = ?, checks = ?, last_checked = ? WHERE url = ?",
            (new_price, checks, now, req.url),
        )

    summary = analyze_change(title, old_price, new_price)
    email_sent = False
    if req.email:
        background_tasks.add_task(send_alert, req.email, title, old_price, new_price, summary)
        email_sent = True

    return {
        "status": "changed",
        "title": title,
        "old_price": old_price,
        "new_price": new_price,
        "checks": checks,
        "last_checked": now,
        "summary": summary,
        "email_sent": email_sent,
    }