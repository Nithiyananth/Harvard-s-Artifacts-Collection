import streamlit as st
import mysql.connector
import pandas as pd

# MySQL connection
connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="18121997",
    database="first_project"
)
cursor = connection.cursor()

# Query dictionary
query_dict = {
    # artifact_metadata table
    "1. Artifacts from 11th century in Byzantine culture": """
        SELECT *
        FROM artifact_metadata
        WHERE century = '11th century' AND culture = 'Byzantine';
    """,
    "2. Unique cultures in artifacts": """
        SELECT DISTINCT culture
        FROM artifact_metadata
        WHERE culture IS NOT NULL;
    """,
    "3. Artifacts from the Archaic Period": """
        SELECT *
        FROM artifact_metadata
        WHERE period = 'Archaic Period';
    """,
    "4. Artifact titles ordered by accession year (desc)": """
        SELECT title, accessionyear
        FROM artifact_metadata
        ORDER BY accessionyear DESC;
    """,
    "5. Number of artifacts per department": """
        SELECT department, COUNT(*) AS total
        FROM artifact_metadata
        GROUP BY department
        ORDER BY total DESC;
    """,

    # artifact_media table
    "6. Artifacts with more than 3 images": """
        SELECT objectid, imagecount
        FROM artifact_media
        WHERE imagecount > 3;
    """,
    "7. Average rank of all artifacts": """
    SELECT AVG(`rank`) AS avg_rank
    FROM artifact_media;
    """,

    "8. Artifacts with mediacount > colorcount": """
        SELECT m.objectid
        FROM artifact_media m
        WHERE mediacount > colorcount;
    """,
    "9. Artifacts created between 1500 and 1600": """
        SELECT *
        FROM artifact_media
        WHERE datebegin >= 1500 AND dateend <= 1600;
    """,
    "10. Artifacts with no media files": """
        SELECT COUNT(*) AS no_media_count
        FROM artifact_metadata a
        LEFT JOIN artifact_media m ON a.id = m.objectid
         WHERE m.objectid IS NULL OR m.mediacount = 0;
    """,

    # artifact_colors table
    "11. All distinct hues": """
        SELECT DISTINCT hue
        FROM artifact_colors
        WHERE hue IS NOT NULL;
    """,
    "12. Top 5 most used colors": """
        SELECT color, COUNT(*) AS count
        FROM artifact_colors
        GROUP BY color
        ORDER BY count DESC
        LIMIT 5;
    """,
    "13. Average coverage percentage per hue": """
        SELECT hue, AVG(percent) AS avg_percent
        FROM artifact_colors
        GROUP BY hue;
    """,
    "14. Colors for artifact ID (example 211723)": """
        SELECT objectid, color
        FROM artifact_colors
        WHERE objectid = 210041;
    """,
    "15. Total number of color entries": """
        SELECT COUNT(*) AS total_colors
        FROM artifact_colors;
    """,

    # Join-based queries
    "16. Titles & hues for Byzantine culture": """
        SELECT m.title, c.hue
        FROM artifact_metadata m
        JOIN artifact_colors c ON m.id = c.objectid
        WHERE m.culture = 'Byzantine';
    """,
    "17. Each artifact title with associated hues": """
        SELECT m.title, c.hue
        FROM artifact_metadata m
        LEFT JOIN artifact_colors c ON m.id = c.objectid;
    """,
    "18. Titles, cultures & media ranks where period is not null": """
        SELECT m.title, m.culture, me.rank
        FROM artifact_metadata m
        JOIN artifact_media me ON m.id = me.objectid
        WHERE m.period IS NOT NULL;
    """,
    "19. Titles ranked in top 10 including hue 'Grey'": """
        SELECT m.title, me.rank, c.hue
        FROM artifact_metadata m
        JOIN artifact_media me ON m.id = me.objectid
        JOIN artifact_colors c ON m.id = c.objectid
        WHERE c.hue = 'Grey'
        ORDER BY me.rank ASC
        LIMIT 10;
    """,
    "20. Artifacts per classification with avg mediacount": """
        SELECT classification, COUNT(*) AS artifact_count, AVG(mediacount) AS avg_media
        FROM artifact_metadata
        GROUP BY classification;
    """
}

# Streamlit app
st.title("🏛️ Harvard Artifacts - Query Explorer")

selected_query = st.selectbox("Select a query to run:", list(query_dict.keys()))

if st.button("Run Query"):
    cursor.execute(query_dict[selected_query])
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]

    df = pd.DataFrame(rows, columns=columns)
    st.dataframe(df)

connection.close()