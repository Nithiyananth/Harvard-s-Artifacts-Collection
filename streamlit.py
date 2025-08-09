import streamlit as st
import mysql.connector
import pandas as pd

#Connection
conn = mysql.connector.connect(
    host='localhost',
    user='root',
    password='18121997',
    database='project'
)
cursor = conn.cursor()

#Title
st.title("\U0001F3DB️ Harvard Artifact SQL Explorer")



#Query
query_dict = {
    "1. Artifacts from 11th century & Byzantine culture":
        "SELECT * FROM artifact_metadata WHERE century = '11th century' AND culture = 'Byzantine';",

    "2. Unique cultures":
        "SELECT DISTINCT culture FROM artifact_metadata WHERE culture IS NOT NULL;",

    "3. List all artifacts from the Archaic Period":
        "SELECT * FROM artifact_metadata WHERE LOWER(period) LIKE '%archaic%';",

    "4. Titles ordered by accession year (desc)":
        "SELECT title FROM artifact_metadata ORDER BY accessionyear DESC;",

    "5. Artifacts count per department":
        "SELECT department, COUNT(*) AS count FROM artifact_metadata GROUP BY department;",

    "6. Artifacts with more than 3 images":
        "SELECT objectid, mediacount FROM artifact_media WHERE mediacount > 3;",

     "7. Average media rankk":
        "SELECT AVG(rankk) AS avg_rankk FROM artifact_media WHERE rankk IS NOT NULL;",

    "8. Artifacts with mediacount > colorcount":
        """
        SELECT m.objectid
        FROM artifact_media m
        JOIN (
            SELECT objectid, COUNT(*) AS colorcount
            FROM artifact_colors
            GROUP BY objectid
        ) c ON m.objectid = c.objectid
        WHERE m.mediacount > c.colorcount;
        """,

    "9. Artifacts created between 1500-1600":
    """
    SELECT m.*
    FROM artifact_metadata m
    JOIN artifact_media md ON m.id = md.objectid
    WHERE md.datebegin >= 1500 AND md.dateend <= 1600;
    """,


    "10. Artifacts with no media files":
        "SELECT m.* FROM artifact_metadata m LEFT JOIN artifact_media md ON m.id = md.objectid WHERE md.objectid IS NULL;",

    "11. Distinct hues":
        "SELECT DISTINCT hue FROM artifact_colors;",

    "12. Top 5 most used colors":
        "SELECT hue, COUNT(*) as count FROM artifact_colors GROUP BY hue ORDER BY count DESC LIMIT 5;",

    "13. Average coverage % per hue":
        "SELECT hue, AVG(percent) AS avg_coverage FROM artifact_colors GROUP BY hue;",

    "14. Colors for Artifact ID = 5146":
        "SELECT hue FROM artifact_colors WHERE objectid = 5146;",

    "15. Total color entries":
        "SELECT COUNT(*) FROM artifact_colors;",

    "16. Titles and hues for Byzantine culture":
        """
        SELECT m.title, c.hue
        FROM artifact_metadata m
        JOIN artifact_colors c ON m.id = c.objectid
        WHERE m.culture = 'Byzantine';
        """,

    "17. Each title with associated hues":
        """
        SELECT m.title, c.hue
        FROM artifact_metadata m
        JOIN artifact_colors c ON m.id = c.objectid;
        """,

    "18. Titles, cultures, media rankk (period not null)":
        """
        SELECT m.title, m.culture, md.rankk
        FROM artifact_metadata m
        JOIN artifact_media md ON m.id = md.objectid
        WHERE m.period IS NOT NULL;
        """,

    "19. Top 10 rankked artifacts with Grey hue":
        """
        SELECT DISTINCT m.title, md.rankk
        FROM artifact_metadata m
        JOIN artifact_media md ON m.id = md.objectid
        JOIN artifact_colors c ON m.id = c.objectid
        WHERE c.hue = 'Grey'
        ORDER BY md.rankk
        LIMIT 10;
        """,

    "20. Artifacts per classification with avg mediacount":
        """
        SELECT md.classification, COUNT(*) AS artifact_count, AVG(m.mediacount) AS avg_media
        FROM artifact_metadata md
        JOIN artifact_media m ON md.id = m.objectid
        GROUP BY md.classification;
        """
}

selected_query_label = st.selectbox("\U0001F4CA Select a Query to Run", list(query_dict.keys()))

if selected_query_label:
    try:
        query = query_dict[selected_query_label]
        cursor.execute(query)
        result = cursor.fetchall()

        columns = [i[0] for i in cursor.description]

        df = pd.DataFrame(result, columns=columns)
        st.dataframe(df)
    except Exception as e:
        st.error(f"An error occurred: {e}")


cursor.close()
conn.close()