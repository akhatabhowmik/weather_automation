import streamlit as st
import requests
import pandas as pd
import time

st.set_page_config(page_title="Weather Dashboard", layout="centered")

st.title("🌤 Weather Dashboard")

# -----------------------------
# INPUT
# -----------------------------
city = st.text_input("Enter City")

# -----------------------------
# FETCH LATEST WEATHER
# -----------------------------
if st.button("Get Latest Weather"):

    if not city:
        st.warning("Please enter a city")
    else:
        url = f"http://127.0.0.1:8000/weather/latest?city={city}"

        with st.spinner("Fetching weather data..."):
            res = requests.get(url)
            data = res.json()

        # -----------------------------
        # HANDLE "NOT READY" CASE
        # -----------------------------
        if "message" in data:
            st.warning(data["message"])

            st.info("Retrying once...")

            time.sleep(2)

            res = requests.get(url)
            data = res.json()

        # -----------------------------
        # DISPLAY DATA
        # -----------------------------
        if "city" in data:
            st.success("Weather data loaded")

            st.subheader(f"📍 {data['city']}")
            st.write(f"🌍 Country: {data['country']}")
            st.write(f"🌡 Temperature: {data['temperature']} °C")
            st.write(f"🌥 Condition: {data['condition']}")
            st.write(f"💧 Humidity: {data['humidity']}%")
            st.write(f"🕒 Timestamp: {data['timestamp']}")
        else:
            st.error("No valid data received")


# -----------------------------
# HISTORY SECTION
# -----------------------------
st.markdown("---")

if st.button("Show Weather History"):

    if not city:
        st.warning("Please enter a city")
    else:
        url = f"http://127.0.0.1:8000/weather/history?city={city}"

        with st.spinner("Loading history..."):
            res = requests.get(url)
            data = res.json()

        if isinstance(data, list) and len(data) > 0:
            df = pd.DataFrame(data)

            st.subheader("📊 Weather History")
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No history found for this city")


# -----------------------------
# FOOTER
# -----------------------------
st.markdown("---")
st.caption("Weather pipeline: Streamlit → FastAPI → n8n → PostgreSQL")