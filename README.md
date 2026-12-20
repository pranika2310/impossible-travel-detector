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
Singapore in two hours.<img width="1896" height="650" alt="Screenshot 2026-12-20 134046" src="https://github.com/user-attachments/assets/93c07575-8a6f-40ad-9a30-d1ad99ca4727" />
<img width="1912" height="651" alt="Screenshot 2026-12-20 134027" src="https://github.com/user-attachments/assets/fd4690b1-acad-4b50-8980-47918572cf90" />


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
