# 🌤 Weather Data Pipeline

A fully automated weather data pipeline that fetches real-time weather information, stores it in a PostgreSQL database, and serves it through a REST API to a Streamlit dashboard — all orchestrated with n8n and containerized with Docker.

---

## 🔁 How It Works

```
User (Streamlit) → FastAPI → n8n Webhook → External Weather API → n8n → PostgreSQL → FastAPI → Streamlit
```

1. A user enters a city name in the **Streamlit** dashboard and clicks "Get Latest Weather"
2. **FastAPI** receives the request and triggers an **n8n webhook**
3. **n8n** calls the external Weather API, parses the response, and writes the data into **PostgreSQL** (both a history table and a latest-per-city table)
4. **FastAPI** then reads the freshly written data from the database and returns it to **Streamlit**
5. The user sees current temperature, condition, humidity, and timestamp — instantly

---

## 🛠 Tech Stack

| Technology | Role | Why |
|---|---|---|
| **n8n** | Workflow automation & data ingestion | Visual, no-code pipeline builder — easy to modify triggers, add transformations, or swap APIs without touching code |
| **PostgreSQL** | Persistent data storage | Reliable relational database; supports both point-in-time latest reads and full historical queries |
| **FastAPI** | REST API backend | Lightweight, fast, and async-ready; acts as a clean interface between the frontend and the database |
| **Streamlit** | Frontend dashboard | Turns Python scripts into interactive web UIs with zero frontend code |
| **Docker & Docker Compose** | Containerization & orchestration | Ensures the entire stack (n8n + PostgreSQL) runs identically on any machine with a single command |

---

## 📁 Project Structure

```
weather_api/
├── main.py              # FastAPI backend — API routes for latest weather & history
├── app.py               # Streamlit frontend dashboard
├── db.py                # PostgreSQL connection helper
├── docker-compose.yml   # Spins up n8n + PostgreSQL containers
├── weather_backup.sql   # Database snapshot for restoring state
├── requirements.txt     # Python dependencies
└── .gitignore
```

---

## 🗄 Database Schema

**`weather_data`** — Full historical log of every fetch
| Column | Type | Description |
|---|---|---|
| id | integer | Auto-incrementing primary key |
| city | varchar | City name |
| country | varchar | Country name |
| temperature | float | Temperature in °C |
| condition | varchar | Weather condition (e.g. Mist, Clear) |
| humidity | integer | Humidity percentage |
| timestamp | timestamp | Time of data fetch |

**`weather_latest`** — One row per city, always the most recent reading (upsert pattern)

---

## 🚀 Running Locally

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- Python 3.10+

### Step 1 — Start the containers (n8n + PostgreSQL)
```bash
docker-compose up -d
```
On first run, PostgreSQL is automatically seeded from `weather_backup.sql`.

### Step 2 — Import the n8n workflow
1. Open **http://localhost:5678**
2. Go to **Settings → Import from file** and upload your workflow JSON
3. In the **PostgreSQL node**, set credentials:
   - Host: `postgres` (Docker service name — not `localhost`)
   - Port: `5432`, Database: `weatherdb`, User/Password: `postgres`
4. Re-enter your Weather API key in the HTTP Request node
5. **Activate** the workflow

### Step 3 — Start the FastAPI backend
```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

### Step 4 — Launch the Streamlit dashboard
```bash
streamlit run app.py
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/weather/latest?city={city}` | Triggers n8n and returns the latest weather for a city |
| GET | `/weather/history?city={city}` | Returns the last 20 weather records for a city |
| GET | `/health` | Health check |

---

## 📈 Scaling & What's Next

This project is built as a pipeline, which makes it naturally extensible:

- **More cities** — Add a scheduled n8n trigger to poll multiple cities automatically every hour, building a rich historical dataset without any user input
- **Alerts** — Add an n8n node to send a Slack or email notification when temperature crosses a threshold
- **Analytics** — Connect a tool like Grafana or Metabase directly to PostgreSQL for beautiful auto-updating charts
- **Multi-source data** — Swap or combine weather APIs in n8n (no backend code changes needed) to compare data across providers
- **Cloud deployment** — Move the Docker Compose setup to a cloud VM (Railway, Render, or a simple VPS) so the pipeline runs 24/7 without a local machine

The key design decision — keeping n8n as the data layer and FastAPI as a read-only interface — means the ingestion logic and the API can evolve independently.

---

## 🔒 Notes

- Database credentials in `docker-compose.yml` are for local development only. Use environment variables or Docker secrets in production.
- `weather_backup.sql` is excluded from version control (`.gitignore`) as it may contain location data.
