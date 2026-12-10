# USGS Earthquake Data Analysis Project

## Project Overview

This project collects, processes, stores, and analyzes earthquake data using the USGS Earthquake API. It uses Python for data collection and preprocessing, MySQL for database storage and SQL analysis, and Streamlit for interactive data visualization.

## Technologies Used

- Python
- Pandas
- USGS Earthquake API
- MySQL
- SQLAlchemy
- Streamlit
- Jupyter Notebook

## Project Workflow

1. **Data Collection:** Retrieve earthquake records from the USGS Earthquake API.
2. **Data Cleaning:** Process missing values, duplicates, timestamps, and data types using Python and Pandas.
3. **Data Transformation:** Create additional analytical columns such as year, month, day, day of week, depth category, and earthquake strength.
4. **Database Integration:** Store the processed earthquake records in MySQL using SQLAlchemy.
5. **SQL Analysis:** Analyze earthquake magnitude, depth, yearly and monthly trends, tsunami records, and other earthquake characteristics.
6. **Dashboard Development:** Present analytical results through an interactive Streamlit dashboard.

## Data Source

USGS Earthquake API:

https://earthquake.usgs.gov/fdsnws/event/1/

## Project Files

- `proj.py` – Data collection, preprocessing, and MySQL integration.
- `app.py` – Streamlit dashboard.
- `proj.ipynb` – Jupyter Notebook.
- `requirements.txt` – Python dependencies.
- `.env.example` – Sample database configuration.
- `.gitignore` – Excludes confidential and temporary files.

## Installation and Setup

1. Clone or download this repository.
2. Install dependencies:

   `pip install -r requirements.txt`

3. Create a `.env` file using `.env.example` as a template.
4. Enter your own MySQL database credentials in `.env`.
5. Run the Streamlit application:

   `python -m streamlit run app.py`

## Security

Database credentials are stored in environment variables and should never be committed to the public repository.

## Author

Earthquake Data Analysis Project
