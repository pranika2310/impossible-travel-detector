import csv
import math
from datetime import datetime
from pathlib import Path

SPEED_LIMIT = 900  # kilometres per hour
MIN_DISTANCE = 500  # kilometres

LOG_FILE = Path(__file__).resolve().parent / "login_logs.csv"


def distance_km(first, second):
    lat1 = math.radians(float(first["latitude"]))
    lon1 = math.radians(float(first["longitude"]))
    lat2 = math.radians(float(second["latitude"]))
    lon2 = math.radians(float(second["longitude"]))

    a = (
        math.sin((lat2 - lat1) / 2) ** 2
        + math.cos(lat1) * math.cos(lat2)
        * math.sin((lon2 - lon1) / 2) ** 2
    )

    return 2 * 6371 * math.asin(min(1.0, math.sqrt(a)))


logins_by_user = {}

with LOG_FILE.open(encoding="utf-8-sig", newline="") as file:
    for row in csv.DictReader(file):
        if row["status"].strip().lower() != "success":
            continue

        row["time"] = datetime.fromisoformat(
            row["timestamp"].strip().replace("Z", "+00:00")
        )

        user = row["user"].strip()
        logins_by_user.setdefault(user, []).append(row)


alert_count = 0
alert_rows = []
for user, logins in logins_by_user.items():
    logins.sort(key=lambda event: event["time"])

    for first, second in zip(logins, logins[1:]):
        distance = distance_km(first, second)

        minutes = (
            second["time"] - first["time"]
        ).total_seconds() / 60

        speed = distance / (minutes / 60) if minutes else float("inf")

        if distance >= MIN_DISTANCE and speed > SPEED_LIMIT:
            alert_count += 1

            alert_rows.append([
                user,
                first["timestamp"], first["city"], first["ip"],
                first["latitude"], first["longitude"], first["status"],
                second["timestamp"], second["city"], second["ip"],
                second["latitude"], second["longitude"], second["status"],
                round(distance, 2), round(minutes, 2),
                round(speed, 2) if minutes else "",
                SPEED_LIMIT, MIN_DISTANCE
            ])

            print("\nPOSSIBLE IMPOSSIBLE TRAVEL")
            print(f"User: {user}")

            print(
                f"First login:  {first['city']} | "
                f"{first['timestamp']} | {first['ip']}"
            )

            print(
                f"Second login: {second['city']} | "
                f"{second['timestamp']} | {second['ip']}"
            )

            print(f"Distance: {distance:,.0f} km")
            print(f"Time between logins: {minutes:,.1f} minutes")

            if minutes == 0:
                print("Required speed: not calculable (same timestamp)")
            else:
                print(f"Required speed: {speed:,.0f} km/h")

            print(
                f"Rule: distance >= {MIN_DISTANCE} km "
                f"and speed > {SPEED_LIMIT} km/h"
            )
            print("-" * 45)

print(f"\nTotal alerts: {alert_count}")
report_file = Path(__file__).resolve().parent / "alerts.csv"

with report_file.open("w", newline="", encoding="utf-8") as report:
    writer = csv.writer(report)

    writer.writerow([
        "user",
        "first_timestamp", "first_city", "first_ip",
        "first_latitude", "first_longitude", "first_status",
        "second_timestamp", "second_city", "second_ip",
        "second_latitude", "second_longitude", "second_status",
        "distance_km", "elapsed_minutes", "speed_kmh",
        "speed_limit_kmh", "minimum_distance_km"
    ])

    writer.writerows(alert_rows)

print(f"Alert report saved to: {report_file}")