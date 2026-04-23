from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import requests
from db import get_connection

app = FastAPI()

# CORS for Streamlit
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🔥 Your n8n webhook URL
N8N_WEBHOOK = "http://127.0.0.1:5678/webhook/weather"

def trigger_n8n(city):
    url = f"{N8N_WEBHOOK}?city={city}"
    res = requests.get(url)
    return res

# -----------------------------
# 1. Trigger automation + return latest
# -----------------------------
@app.get("/weather/latest")
def get_latest(city: str):

    # trigger n8n using GET (IMPORTANT FIX)
    requests.get(f"http://127.0.0.1:5678/webhook/weather?city={city}")

    # then read DB
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT city, country, temperature, condition, humidity, timestamp
        FROM weather_latest
        WHERE city = %s
    """, (city,))

    row = cur.fetchone()
    conn.close()

    if not row:
        return {"message": "Data not ready yet"}

    return {
        "city": row[0],
        "country": row[1],
        "temperature": row[2],
        "condition": row[3],
        "humidity": row[4],
        "timestamp": row[5]
    }


# -----------------------------
# 2. Get history data
# -----------------------------
@app.get("/weather/history")
def get_history(city: str):

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT city, country, temperature, condition, humidity, timestamp
        FROM weather_data
        WHERE city = %s
        ORDER BY timestamp DESC
        LIMIT 20
    """, (city,))

    rows = cur.fetchall()
    conn.close()

    return [
        {
            "city": r[0],
            "country": r[1],
            "temperature": r[2],
            "condition": r[3],
            "humidity": r[4],
            "timestamp": r[5]
        }
        for r in rows
    ]


# -----------------------------
# 3. Health check
# -----------------------------
@app.get("/health")
def health():
    return {"status": "ok"}