import requests
import time
import mysql.connector

api_key = "2a2e3ddf-78bd-4f57-98ae-4b0a3563f639"

# ✅ Step 1: Get classifications with ≥2500 records
url_class = "https://api.harvardartmuseums.org/classification"
params_class = {"apikey": api_key, "size": 100}
response = requests.get(url_class, params=params_class)
data = response.json()

classifications = []
for record in data['records']:
    if record.get('objectcount', 0) >= 2500:
        classifications.append(record['name'])

print("🎯 All classifications with ≥2500 records:")
print(classifications)

# ✅ Step 2: Filter only your chosen ones
chosen_classes = [c for c in classifications if c in [
    "Photographs", "Drawings", "Prints", "Paintings", "Sculpture"
]]

print("\n✅ Final chosen classifications:")
print(chosen_classes)

# ✅ Step 3: Fetch artifacts for chosen classifications
url_obj = "https://api.harvardartmuseums.org/object"
all_objects = []

for cls in chosen_classes:
    print(f"\n📂 Classification: {cls}")
    
    for page in range(1, 26):  # 25 pages × 100 = 2500
        params_obj = {
            'apikey': api_key,
            'classification': cls,
            'size': 100,
            'page': page
        }

        try:
            response_obj = requests.get(url_obj, params=params_obj, timeout=30)
            data_obj = response_obj.json()
        except Exception as e:
            print(f"❌ Error fetching {cls} - Page {page}: {e}")
            continue

        if 'records' not in data_obj:
            print(f"⚠️ Page {page} missing records for {cls}")
            continue

        print(f"✅ {cls} - Page {page} - Records: {len(data_obj['records'])}")
        all_objects.extend(data_obj['records'])
        time.sleep(0.5)  # prevent rate limiting

print(f"\n📦 Total artifacts fetched: {len(all_objects)}")

# ✅ Step 4: Transform into metadata, media, colors lists
artifact_metadata = []
artifact_media = []
artifact_colors = []

for obj in all_objects:
    artifact_metadata.append(dict(
        id=obj.get('id'),
        title=obj.get('title'),
        culture=obj.get('culture'),
        period=obj.get('period'),
        century=obj.get('century'),
        medium=obj.get('medium'),
        dimensions=obj.get('dimensions'),
        description=obj.get('description'),
        department=obj.get('department'),
        classification=obj.get('classification'),
        accessionyear=obj.get('accessionyear'),
        accessionmethod=obj.get('accessionmethod'),
        datebegin=obj.get('datebegin'),
        dateend=obj.get('dateend'),
        mediacount=obj.get('mediacount')
    ))

    artifact_media.append(dict(
        objectid=obj.get('id'),
        imagecount=obj.get('imagecount'),
        mediacount=obj.get('mediacount'),
        colorcount=obj.get('colorcount'),
        rank=obj.get('rank'),
        datebegin=obj.get('datebegin'),
        dateend=obj.get('dateend')
    ))

    if obj.get('colors'):
        for c in obj['colors']:
            artifact_colors.append(dict(
                objectid=obj.get('id'),
                color=c.get('color'),
                spectrum=c.get('spectrum'),
                hue=c.get('hue'),
                percent=c.get('percent'),
                css3=c.get('css3')
            ))

# ✅ Step 5: Connect MySQL and create tables
connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="18121997",
    database="first_project"
)
cursor = connection.cursor()
print("🗄️ MySQL connection established")

cursor.execute("""
CREATE TABLE IF NOT EXISTS artifact_metadata (
    id INT PRIMARY KEY,
    title VARCHAR(500),
    culture VARCHAR(255),
    period VARCHAR(255),
    century VARCHAR(100),
    medium VARCHAR(255),
    dimensions VARCHAR(255),
    description TEXT,
    department VARCHAR(255),
    classification VARCHAR(255),
    accessionyear INT,
    accessionmethod VARCHAR(255),
    datebegin INT,
    dateend INT,
    mediacount INT
) ENGINE=InnoDB;
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS artifact_media (
    objectid INT,
    imagecount INT,
    mediacount INT,
    colorcount INT,
    `rank` INT,
    datebegin INT,
    dateend INT,
    FOREIGN KEY (objectid) REFERENCES artifact_metadata(id)
) ENGINE=InnoDB;
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS artifact_colors (
    objectid INT NOT NULL,
    color TEXT,
    spectrum TEXT,
    hue TEXT,
    percent FLOAT,
    css3 TEXT,
    FOREIGN KEY (objectid) REFERENCES artifact_metadata(id)
) ENGINE=InnoDB;
""")

connection.commit()

# ✅ Step 6: Insert data into MySQL
for row in artifact_metadata:
    cursor.execute("""
        INSERT IGNORE INTO artifact_metadata
        (id, title, culture, period, century, medium, dimensions, description,
         department, classification, accessionyear, accessionmethod, datebegin, dateend, mediacount)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        row['id'], row['title'], row['culture'], row['period'], row['century'],
        row['medium'], row['dimensions'], row['description'],
        row['department'], row['classification'],
        row['accessionyear'], row['accessionmethod'],
        row['datebegin'], row['dateend'], row['mediacount']
    ))

for row in artifact_media:
    cursor.execute("""
        INSERT IGNORE INTO artifact_media
        (objectid, imagecount, mediacount, colorcount, `rank`, datebegin, dateend)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (
        row['objectid'], row['imagecount'], row['mediacount'],
        row['colorcount'], row['rank'], row['datebegin'], row['dateend']
    ))

for row in artifact_colors:
    cursor.execute("""
        INSERT IGNORE INTO artifact_colors
        (objectid, color, spectrum, hue, percent, css3)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (
        row['objectid'], row['color'], row['spectrum'],
        row['hue'], row['percent'], row['css3']
    ))

connection.commit()
print("✅ Data inserted into all tables.")
connection.close()
