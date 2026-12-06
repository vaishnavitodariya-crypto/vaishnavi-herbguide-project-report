
import csv
import sqlite3

# Connect to database
conn = sqlite3.connect("herbguide.db")
cursor = conn.cursor()

# Read CSV file
with open("plants.csv", "r", encoding="utf-8-sig", newline="") as file:

    # Detect CSV separator
    sample = file.read(4096)
    file.seek(0)

    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        reader = csv.DictReader(file, dialect=dialect)
    except csv.Error:
        reader = csv.DictReader(file, delimiter=",")

    plants = list(reader)

# Expected column names
required_columns = [
    "plant_name", "scientific_name", "benefits", "uses",
    "parts_used", "precautions", "recommended_amount",
    "how_to_use", "when_not_to_use", "side_effects",
    "category", "image_path", "source_reference"
]

# Clean column names
if plants and plants[0]:
    plants = [
        {
            (key or "").strip().lower(): (value or "").strip()
            for key, value in plant.items()
        }
        for plant in plants
    ]

# Validate headings
if not plants or not all(key in plants[0] for key in required_columns):
    print("CSV headings are incorrect!")
    print("Please check plants.csv.")
    conn.close()
    exit()

# Import plants
imported = 0

for plant in plants:
    if not plant["plant_name"]:
        continue

    cursor.execute("""
        INSERT INTO plants (
            plant_name, scientific_name, benefits, uses,
            parts_used, precautions, recommended_amount,
            how_to_use, when_not_to_use, side_effects,
            category, image_path, source_reference
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, tuple(plant[key] for key in required_columns))

    imported += 1

conn.commit()

cursor.execute("SELECT COUNT(*) FROM plants")

print("Plants imported successfully!")
print("New plants imported:", imported)
print("Total plants in database:", cursor.fetchone()[0])

conn.close()
