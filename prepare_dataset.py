#!/usr/bin/env python3
"""
prepare_dataset.py
Generates and preprocesses a synthetic dataset for crime prediction.
Creates CSV files and sample metadata for downstream training.
"""
import csv
import random
import math
import datetime
import json
from collections import defaultdict
from pathlib import Path

OUT_DIR = Path("data")
OUT_DIR.mkdir(exist_ok=True)

LOCATIONS = [
    "Downtown", "Northside", "East End", "West End", "Riverside",
    "University District", "Industrial Park", "Suburbia", "Harbor", "Old Town"
]

CRIME_TYPES = ["theft", "assault", "burglary", "vandalism", "drug", "fraud"]

def generate_timestamp(start_year=2020, end_year=2024):
    start = datetime.datetime(start_year, 1, 1)
    end = datetime.datetime(end_year, 12, 31)
    delta = end - start
    random_seconds = random.randint(0, int(delta.total_seconds()))
    ts = start + datetime.timedelta(seconds=random_seconds)
    return ts.isoformat()

def generate_record(i):
    location = random.choice(LOCATIONS)
    crime_type = random.choice(CRIME_TYPES)
    hour = random.randint(0, 23)
    weekday = random.randint(0, 6)
    temperature = round(random.uniform(-5, 40), 1)
    population_density = round(random.uniform(100, 10000), 1)
    nearby_establishments = random.randint(0, 50)
    socioeconomic_index = round(random.uniform(0, 1), 3)
    previous_incidents = random.randint(0, 50)
    # Risk score is synthetic but varied by some features
    score = (previous_incidents * 0.4 +
             (50 - socioeconomic_index * 50) * 0.2 +
             (population_density / 2000) * 0.2 +
             (nearby_establishments / 30) * 0.2 +
             (1 if hour >= 22 or hour <= 4 else 0) * 5)
    # Convert to label: 1 means likely crime-prone in next window
    label = 1 if score + random.uniform(-10, 10) > 10 else 0

    return {
        "id": i,
        "timestamp": generate_timestamp(),
        "location": location,
        "crime_type": crime_type,
        "hour": hour,
        "weekday": weekday,
        "temperature": temperature,
        "population_density": population_density,
        "nearby_establishments": nearby_establishments,
        "socioeconomic_index": socioeconomic_index,
        "previous_incidents": previous_incidents,
        "risk_score": round(score, 2),
        "label": label
    }

def write_csv(filename, rows, fieldnames):
    with open(OUT_DIR / filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)

def generate_dataset(n=20000, train_split=0.8):
    rows = [generate_record(i) for i in range(1, n+1)]
    random.shuffle(rows)
    split = int(len(rows) * train_split)
    train = rows[:split]
    test = rows[split:]
    fieldnames = list(rows[0].keys())
    write_csv("train.csv", train, fieldnames)
    write_csv("test.csv", test, fieldnames)
    meta = {
        "generated_at": datetime.datetime.utcnow().isoformat(),
        "rows_total": n,
        "fields": fieldnames,
        "locations": LOCATIONS,
        "crime_types": CRIME_TYPES
    }
    with open(OUT_DIR / "meta.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print(f"Dataset generated: {len(train)} train, {len(test)} test")

if __name__ == "__main__":
    generate_dataset(20000)
