import mysql.connector
import os
from dotenv import load_dotenv
load_dotenv()


import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

# MySQL Connection
connection_url = URL.create(
    drivername="mysql+mysqlconnector",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    database=os.getenv("DB_NAME")
)

engine = create_engine(connection_url)

# Page Configuration
st.set_page_config(
    page_title="Earthquake Analytics",
    page_icon="🌍",
    layout="wide"
)
st.title("Earthquake Data Analysis Dashboard")

# Sidebar
st.sidebar.title("🌍 Earthquake Analytics")
st.sidebar.write(
    "USGS Earthquake Data Analysis Project"
)
st.sidebar.divider()
st.sidebar.info(
    "Dataset: January 2021 - November 2026"
)
st.sidebar.write("Total Records: 124,212")
st.sidebar.caption(
    "Developed using Python, Pandas, MySQL and Streamlit"
)

# Dashboard Title
#st.title("Earthquake Data Analysis Dashboard")
#st.write(
#    "Select any problem statement to run the corresponding SQL query."
#)

# Yearly Earthquake Trend
st.subheader("Yearly Earthquake Trend")
yearly_data = pd.read_sql("""
    SELECT
        YEAR(time) AS year,
        COUNT(*) AS total_earthquakes
    FROM earthquakes
    GROUP BY YEAR(time)
    ORDER BY year
""", engine)
st.bar_chart(
    yearly_data,
    x="year",
    y="total_earthquakes"
)
# Magnitude Distribution
st.subheader("Earthquake Magnitude Distribution")
magnitude_data = pd.read_sql("""
    SELECT
        ROUND(mag, 0) AS magnitude,
        COUNT(*) AS total_earthquakes
    FROM earthquakes
    WHERE mag IS NOT NULL
    GROUP BY ROUND(mag, 0)
    ORDER BY magnitude
""", engine)
st.bar_chart(
    magnitude_data,
    x="magnitude",
    y="total_earthquakes"
)
# Earthquake Depth Category
st.subheader("Earthquake Depth Distribution")
depth_data = pd.read_sql("""
    SELECT
        depth_category,
        COUNT(*) AS total_earthquakes
    FROM earthquakes
    GROUP BY depth_category
    ORDER BY total_earthquakes DESC
""", engine)
st.bar_chart(
    depth_data,
    x="depth_category",
    y="total_earthquakes"
)

# Country-wise Earthquake Analysis
st.subheader("Top 10 Countries by Earthquake Count")
country_data = pd.read_sql("""
    SELECT
        country,
        COUNT(*) AS total_earthquakes
    FROM earthquakes
    WHERE country IS NOT NULL
    GROUP BY country
    ORDER BY total_earthquakes DESC
    LIMIT 10
""", engine)
st.bar_chart(
    country_data,
    x="country",
    y="total_earthquakes"
)

st.write(
    "Select any problem statement to run the corresponding SQL query."
)
# SQL Queries
queries = {

    "1. Top 10 Strongest Earthquakes": """
        SELECT id, time, place, mag
        FROM earthquakes
        WHERE mag IS NOT NULL
        ORDER BY mag DESC
        LIMIT 10;
    """,

    "2. Top 10 Deepest Earthquakes": """
        SELECT id, time, place, depth_km
        FROM earthquakes
        WHERE depth_km IS NOT NULL
        ORDER BY depth_km DESC
        LIMIT 10;
    """,

    "3. Shallow Earthquakes with Magnitude > 7.5": """
        SELECT id, time, place, depth_km, mag
        FROM earthquakes
        WHERE depth_km < 50 AND mag > 7.5;
    """,

    "5. Average Magnitude by Magnitude Type": """
        SELECT magType, AVG(mag) AS average_magnitude
        FROM earthquakes
        GROUP BY magType
        ORDER BY average_magnitude DESC;
    """,

    "6. Year with Most Earthquakes": """
        SELECT YEAR(time) AS earthquake_year,
               COUNT(*) AS total_earthquakes
        FROM earthquakes
        GROUP BY YEAR(time)
        ORDER BY total_earthquakes DESC;
    """,

    "7. Month with Highest Earthquake Count": """
        SELECT MONTH(time) AS earthquake_month,
               COUNT(*) AS total_earthquakes
        FROM earthquakes
        GROUP BY MONTH(time)
        ORDER BY total_earthquakes DESC;
    """,

    "8. Earthquake Count by Day of Week": """
        SELECT DAYNAME(time) AS earthquake_day,
               COUNT(*) AS total_earthquakes
        FROM earthquakes
        GROUP BY DAYNAME(time)
        ORDER BY total_earthquakes DESC;
    """,

    "9. Earthquake Count by Hour": """
        SELECT HOUR(time) AS earthquake_hour,
               COUNT(*) AS total_earthquakes
        FROM earthquakes
        GROUP BY HOUR(time)
        ORDER BY total_earthquakes DESC;
    """,

    "10. Most Active Reporting Network": """
        SELECT net, COUNT(*) AS total_earthquakes
        FROM earthquakes
        GROUP BY net
        ORDER BY total_earthquakes DESC;
    """,

    "14. Reviewed vs Automatic Earthquakes": """
        SELECT status, COUNT(*) AS total_earthquakes
        FROM earthquakes
        GROUP BY status;
    """,

    "15. Count by Earthquake Type": """
        SELECT type, COUNT(*) AS total_earthquakes
        FROM earthquakes
        GROUP BY type;
    """,

    "16. Count by Data Types": """
        SELECT types, COUNT(*) AS total_earthquakes
        FROM earthquakes
        GROUP BY types
        ORDER BY total_earthquakes DESC;
    """,

    "18. High Station Coverage (NST > 100)": """
        SELECT id, time, place, mag, nst
        FROM earthquakes
        WHERE nst > 100
        ORDER BY nst DESC;
    """,

    "19. Tsunamis per Year": """
        SELECT YEAR(time) AS earthquake_year,
               SUM(tsunami) AS total_tsunamis
        FROM earthquakes
        GROUP BY YEAR(time)
        ORDER BY earthquake_year;
    """,

    "21. Top 5 Countries by Average Magnitude": """
        SELECT country, AVG(mag) AS average_magnitude
        FROM earthquakes
        WHERE time >= DATE_SUB(CURDATE(), INTERVAL 5 YEAR)
          AND country IS NOT NULL
        GROUP BY country
        ORDER BY average_magnitude DESC
        LIMIT 5;
    """,

    "22. Countries with Both Shallow and Deep Earthquakes": """
        SELECT country, YEAR(time) AS earthquake_year,
               MONTH(time) AS earthquake_month
        FROM earthquakes
        WHERE country IS NOT NULL
          AND depth_category IN ('Shallow', 'Deep')
        GROUP BY country, YEAR(time), MONTH(time)
        HAVING COUNT(DISTINCT depth_category) = 2;
    """,

    "23. Year-over-Year Earthquake Growth": """
        SELECT earthquake_year, total_earthquakes, previous_year,
               ROUND(
                   (total_earthquakes - previous_year)
                   / previous_year * 100, 2
               ) AS growth_rate
        FROM (
            SELECT earthquake_year, total_earthquakes,
                   LAG(total_earthquakes) OVER (
                       ORDER BY earthquake_year
                   ) AS previous_year
            FROM (
                SELECT YEAR(time) AS earthquake_year,
                       COUNT(*) AS total_earthquakes
                FROM earthquakes
                GROUP BY YEAR(time)
            ) AS yearly_data
        ) AS growth_data;
    """,

    "24. Top 3 Seismically Active Regions": """
        SELECT place, COUNT(*) AS total_earthquakes,
               AVG(mag) AS average_magnitude
        FROM earthquakes
        GROUP BY place
        ORDER BY total_earthquakes DESC
        LIMIT 3;
    """,

    "25. Average Depth Near Equator": """
        SELECT country, AVG(depth_km) AS average_depth
        FROM earthquakes
        WHERE country IS NOT NULL
          AND latitude BETWEEN -5 AND 5
        GROUP BY country
        ORDER BY average_depth DESC;
    """,

    "26. Shallow to Deep Earthquake Ratio": """
        SELECT country,
               SUM(depth_category = 'Shallow') AS shallow_count,
               SUM(depth_category = 'Deep') AS deep_count,
               ROUND(
                   SUM(depth_category = 'Shallow') /
                   NULLIF(SUM(depth_category = 'Deep'), 0), 2
               ) AS shallow_deep_ratio
        FROM earthquakes
        WHERE country IS NOT NULL
        GROUP BY country
        HAVING deep_count > 0
        ORDER BY shallow_deep_ratio DESC;
    """,

    "27. Magnitude Difference: Tsunami vs Non-Tsunami": """
        SELECT
            (SELECT AVG(mag) FROM earthquakes WHERE tsunami = 1)
            -
            (SELECT AVG(mag) FROM earthquakes WHERE tsunami = 0)
            AS magnitude_difference;
    """,

    "28. Data Reliability by Place": """
        SELECT place,
               AVG(gap) AS average_gap,
               AVG(rms) AS average_rms
        FROM earthquakes
        WHERE place IS NOT NULL
        GROUP BY place
        HAVING AVG(gap) IS NOT NULL
        ORDER BY average_gap DESC
        LIMIT 10;
    """,

    "30. Deep Focus Earthquakes by Region": """
        SELECT place,
               COUNT(*) AS deep_focus_earthquakes
        FROM earthquakes
        WHERE depth_km > 300
        GROUP BY place
        ORDER BY deep_focus_earthquakes DESC
        LIMIT 10;
    """
}

# Dropdown

task = st.selectbox(
    "Choose Problem Statement",
    list(queries.keys())
)

# Run Button
if st.button("Run Query"):

    query = queries[task]

    df = pd.read_sql(query, engine)

    st.subheader(f"Results: {task}")

    st.dataframe(df, use_container_width=True)






