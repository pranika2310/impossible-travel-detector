from pathlib import Path

import pandas as pd
import pydeck as pdk
import streamlit as st


st.set_page_config(
    page_title="Impossible Travel Detector",
    layout="wide"
)

st.title("Impossible Travel Detector")
st.caption("Practice dashboard using simulated login data")
st.button("Refresh dashboard")


# Find the CSV files in the project folder
folder = Path(__file__).resolve().parent
log_file = folder / "login_logs.csv"
alert_file = folder / "alerts.csv"

if not log_file.exists() or not alert_file.exists():
    st.error(
        "Keep login_logs.csv and alerts.csv in the project folder. "
        "Run detector.py to create the alert report."
    )
    st.stop()

logs = pd.read_csv(log_file)
alerts = pd.read_csv(alert_file)


# Show the dashboard summary
col1, col2, col3 = st.columns(3)

col1.metric("Login events", len(logs))
col2.metric("Alerts", len(alerts))
col3.metric("Users with alerts", alerts["user"].nunique())

st.info(
    "This dashboard shows the saved alert report. "
    "An alert is a reason to investigate, not proof of a breach."
)

if alerts.empty:
    st.success("No alerts were found in the saved report.")
    st.stop()


# Let the analyst choose an alert
choice = st.selectbox(
    "Choose an alert to investigate",
    range(len(alerts)),
    format_func=lambda i: (
        f"{alerts.iloc[i]['user']}: "
        f"{alerts.iloc[i]['first_city']} -> "
        f"{alerts.iloc[i]['second_city']} | "
        f"{alerts.iloc[i]['second_timestamp']}"
    ),
)

alert = alerts.iloc[choice]


# Get the coordinates of the two login locations
start_lat = float(alert["first_latitude"])
start_lon = float(alert["first_longitude"])
end_lat = float(alert["second_latitude"])
end_lon = float(alert["second_longitude"])

points = pd.DataFrame([
    {
        "lat": start_lat,
        "lon": start_lon,
        "location": f"First login: {alert['first_city']}"
    },
    {
        "lat": end_lat,
        "lon": end_lon,
        "location": f"Second login: {alert['second_city']}"
    },
])

route = pd.DataFrame([{
    "start_lat": start_lat,
    "start_lon": start_lon,
    "end_lat": end_lat,
    "end_lon": end_lon,
}])


# Draw a line between the locations
line = pdk.Layer(
    "ArcLayer",
    route,
    get_source_position=["start_lon", "start_lat"],
    get_target_position=["end_lon", "end_lat"],
    get_source_color=[255, 80, 120],
    get_target_color=[80, 190, 255],
    width_min_pixels=3,
)

# Draw a marker for each login location
markers = pdk.Layer(
    "ScatterplotLayer",
    points,
    get_position=["lon", "lat"],
    get_fill_color=[255, 100, 130, 220],
    get_radius=80000,
    radius_min_pixels=8,
    pickable=True,
)

longitude_difference = (end_lon - start_lon + 180) % 360 - 180
middle_longitude = (
    start_lon + longitude_difference / 2 + 180
) % 360 - 180

view = pdk.ViewState(
    latitude=(start_lat + end_lat) / 2,
    longitude=middle_longitude,
    zoom=1.4,
)

st.subheader("Login locations")

st.pydeck_chart(
    pdk.Deck(
        map_style=None,
        initial_view_state=view,
        layers=[line, markers],
        tooltip={"text": "{location}"},
    )
)

st.caption(
    "The line connects the two reported locations; "
    "it does not show an actual travel route."
)


# Show the calculation behind the alert
st.subheader("Why was this flagged?")

speed = alert["speed_kmh"]

if pd.isna(speed):
    speed_text = "Not calculable"
else:
    speed_text = f"{speed:,.0f} km/h"

col1, col2, col3 = st.columns(3)

col1.metric("Distance", f"{alert['distance_km']:,.0f} km")
col2.metric(
    "Time between logins",
    f"{alert['elapsed_minutes']:,.1f} min"
)
col3.metric("Required speed", speed_text)


# Show the two login events
st.subheader("Login evidence")

evidence = pd.DataFrame([
    {
        "Login": "First",
        "City": alert["first_city"],
        "Time (UTC)": alert["first_timestamp"],
        "IP address": alert["first_ip"],
    },
    {
        "Login": "Second",
        "City": alert["second_city"],
        "Time (UTC)": alert["second_timestamp"],
        "IP address": alert["second_ip"],
    },
])

st.dataframe(evidence, hide_index=True)

st.download_button(
    "Download the full alert report",
    data=alert_file.read_bytes(),
    file_name="alerts.csv",
    mime="text/csv",
)