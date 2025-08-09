import requests
import mysql.connector

api_key = "2a2e3ddf-78bd-4f57-98ae-4b0a3563f639"
url_class = "https://api.harvardartmuseums.org/classification"
params_class = {"apikey": api_key, "size": 100}
response = requests.get(url_class, params=params_class)
data = response.json()

classifications = []
for record in data['records']:
    if record.get('objectcount', 0) >= 2500:
        classifications.append(record['name'])
print(classifications)

url_obj = "https://api.harvardartmuseums.org/object"
all_objects = []

for cls in classifications:
    for page in range(1, 26):  # 25 pages × 100 = 2500
        params_obj = {
            'apikey': api_key,
            'classification': cls,
            'size': 100,
            'page': page
        }

        response_obj = requests.get(url_obj, params=params_obj)
        data_obj = response_obj.json()

        if 'records' not in data_obj:
            continue
        
        all_objects.extend(data_obj['records'])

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
        accessionmethod=obj.get('accessionmethod')
    ))

    artifact_media.append(dict(
        objectid=obj.get('id'),
        imagecount=obj.get('imagecount'),
        mediacount=obj.get('mediacount'),
        colorcount=obj.get('colorcount'),
        rankk=obj.get('rank'),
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

connection = mysql.connector.connect( host="localhost", user="root", password="18121997", database="project")
cursor = connection.cursor()
print("MySQL connection established")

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
    accessionmethod VARCHAR(255)
) ENGINE=InnoDB;
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS artifact_media (
    objectid INT,
    imagecount INT,
    mediacount INT,
    colorcount INT,
    rankk INT,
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

#Insert into artifact_metadata
for row in artifact_metadata:
    cursor.execute("""
        INSERT IGNORE INTO artifact_metadata
        (id, title, culture, period, century, medium, dimensions, description,
         department, classification, accessionyear, accessionmethod)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        row['id'], row['title'], row['culture'], row['period'], row['century'],
        row['medium'], row['dimensions'], row['description'],
        row['department'], row['classification'],
        row['accessionyear'], row['accessionmethod']
    ))

#Insert into artifact_media
for row in artifact_media:
    cursor.execute("""
        INSERT IGNORE INTO artifact_media
        (objectid, imagecount, mediacount, colorcount, rankk, datebegin, dateend)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (
        row['objectid'], row['imagecount'], row['mediacount'],
        row['colorcount'], row['rankk'], row['datebegin'], row['dateend']
    ))

#Insert into artifact_colors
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
print("Data inserted into all tables.")
connection.close()

import pandas as pd

conn = mysql.connector.connect(host="localhost", user="root", password="18121997", database="project")
cursor = conn.cursor()

def run_query(title, query):
    print(f"\n🔹 {title}")
    cursor.execute(query)
    rows = cursor.fetchall()
    for row in rows[:10]: 
        print(row)
    # print(f"Total Rows: {cursor.rowcount}")

# 1. Artifacts from 11th century & Byzantine culture
run_query("1. Artifacts from 11th century & Byzantine culture",
    "SELECT * FROM artifact_metadata WHERE century = '11th century' AND culture = 'Byzantine';")

# 2. Unique cultures
run_query("2. Unique cultures",
    "SELECT DISTINCT culture FROM artifact_metadata WHERE culture IS NOT NULL;")

# 3. Artifacts from Archaic Period
run_query("3. Artifacts from Archaic Period",
    "SELECT * FROM artifact_metadata WHERE period = 'Archaic';")

# 4. Titles ordered by accession year desc
run_query("4. Titles ordered by accession year (desc)",
    "SELECT title FROM artifact_metadata ORDER BY accessionyear DESC;")

# 5. Count of artifacts per department
run_query("5. Artifact count per department",
    "SELECT department, COUNT(*) FROM artifact_metadata GROUP BY department;")

# 6. Artifacts with more than 3 images
run_query("6. Artifacts with more than 3 images",
    "SELECT * FROM artifact_media WHERE imagecount > 3;")

# 7. Average rankk of artifacts
run_query("7. Average artifact rankk",
    "SELECT AVG(rankk) FROM artifact_media;")

# 8. Artifacts with mediacount > colorcount
run_query("8. Media > Color count artifacts",
    "SELECT * FROM artifact_media WHERE mediacount > colorcount;")

# 9. Artifacts between 1500–1600
run_query("9. Artifacts between 1500 and 1600",
    """SELECT m.*
       FROM artifact_metadata m
       JOIN artifact_media md ON m.id = md.objectid
       WHERE md.datebegin >= 1500 AND md.dateend <= 1600;""")


# 10. Artifacts with no media files
run_query("10. Artifacts with 0 media files",
    "SELECT * FROM artifact_media WHERE mediacount = 0;")

# 11. Distinct hues in dataset
run_query("11. Distinct hues",
    "SELECT DISTINCT hue FROM artifact_colors WHERE hue IS NOT NULL;")

# 12. Top 5 most used colors
run_query("12. Top 5 most used colors",
    "SELECT color, COUNT(*) AS freq FROM artifact_colors GROUP BY color ORDER BY freq DESC LIMIT 5;")

# 13. Average % coverage per hue
run_query("13. Average percent per hue",
    "SELECT hue, AVG(percent) FROM artifact_colors GROUP BY hue;")

# 14. Colors for given artifact ID (example: ID=5146)
run_query("14. Colors for artifact ID = 5146",
    "SELECT * FROM artifact_colors WHERE objectid = 5146;")

# 15. Total color entries
run_query("15. Total color entries",
    "SELECT COUNT(*) FROM artifact_colors;")

# 16. Titles and hues for Byzantine culture
run_query("16. Titles and hues for Byzantine culture",
    """SELECT m.title, c.hue
       FROM artifact_metadata m
       JOIN artifact_colors c ON m.id = c.objectid
       WHERE m.culture = 'Byzantine';""")

# 17. Artifact titles with their hues
run_query("17. Titles with hues",
    """SELECT m.title, c.hue
       FROM artifact_metadata m
       JOIN artifact_colors c ON m.id = c.objectid
       WHERE c.hue IS NOT NULL;""")

# 18. Titles, cultures, and rankk where period is not null
run_query("18. Titles, cultures, rankk where period not null",
    """SELECT m.title, m.culture, media.rankk
       FROM artifact_metadata m
       JOIN artifact_media media ON m.id = media.objectid
       WHERE m.period IS NOT NULL;""")

# 19. Top 10 rankked artifacts with hue 'Grey'
run_query("19. Top 10 rankked artifacts with hue 'Grey'",
    """SELECT DISTINCT m.title, media.rankk
       FROM artifact_metadata m
       JOIN artifact_media media ON m.id = media.objectid
       JOIN artifact_colors c ON m.id = c.objectid
       WHERE c.hue = 'Grey'
       ORDER BY media.rankk ASC
       LIMIT 10;""")

# 20. Artifacts per classification with avg media count
run_query("20. Count per classification & avg mediacount",
    """SELECT m.classification, COUNT(*) AS artifact_count, AVG(media.mediacount) AS avg_media
       FROM artifact_metadata m
       JOIN artifact_media media ON m.id = media.objectid
       GROUP BY m.classification
       ORDER BY artifact_count DESC;""")

cursor.close()
conn.close()

