# Impossible Travel Detector

A beginner SOC project that analyses simulated login events for
potentially impossible travel.

## What it does

- Compares consecutive successful logins for each user.
- Calculates distance and estimated travel speed using supplied coordinates.
- Generates a CSV alert report with the login evidence.
- Displays alerts, locations and calculations in a Streamlit dashboard.

## Example

The sample dataset contains seven fictional login events. It produces
two alerts: New York to Tokyo in 30 minutes, and San Francisco to
Singapore in two hours.

## How to run

1. Install the dependencies:
   `python -m pip install -r requirements.txt`
2. Generate the alert report:
   `python detector.py`
3. Start the dashboard:
   `python -m streamlit run dashboard.py`
4. Open the local URL displayed in the terminal.

## Limitations

The logs and locations are simulated. The project does not collect live
login data or look up locations from IP addresses. An alert needs
investigation and does not by itself prove an account was compromised.
VPNs and inaccurate location data can produce false positives.

After changing the login logs, run the detector again and refresh the
dashboard.
