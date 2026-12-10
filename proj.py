import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
load_dotenv()

import pandas as pd
import requests
from datetime import datetime
import pprint
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

all_records = []
start_year = 2021
end_year = 2026
end_month=11
url = "https://earthquake.usgs.gov/fdsnws/event/1/query"
earthquake_data = []

for year in range(start_year, end_year + 1):

    #if year == start_year:
    #    first_month = 12
    #else:
    #    first_month = 1

    if year == end_year:
        last_month = end_month
    else:
        last_month = 12

    for month in range(1, last_month + 1):

        start_date = f"{year}-{month:02d}-01"

        if month == 12:
            end_date = f"{year+1}-01-01"
        else:
            end_date = f"{year}-{month+1:02d}-01"

        print(start_date, "___", end_date)

        params = {
            'format': 'geojson',
            'starttime': start_date,
            'endtime': end_date,
            'minmagnitude': 3
        }

        print(params)

        response = requests.get(url, params=params)
        print(response.status_code)
        response.raise_for_status()

        data = response.json()
        features = data["features"]

        for event in features:

            properties = event["properties"]
            geometry = event["geometry"]
            coordinates = geometry["coordinates"]

            earthquake = {
                'id': event['id'],
                'time': properties.get('time'),
                'updated': properties.get('updated'),
                'latitude': coordinates[1],
                'longitude': coordinates[0],
                'depth_km': coordinates[2],
                'mag': properties.get('mag'),
                "magType": properties.get("magType"),
                'place': properties.get('place'),
                'status': properties.get('status'),
                'tsunami': properties.get('tsunami'),
                'sig': properties.get('sig'),
                'net': properties.get('net'),
                'nst': properties.get('nst'),
                'dmin': properties.get('dmin'),
                'rms': properties.get('rms'),
                'gap': properties.get('gap'),
                "magError": properties.get("magError"),
                'depthError': properties.get('depthError'),
                'magnst': properties.get('magnst'),
                'locationSource': properties.get('locationSource'),
                'magSource': properties.get('magSource'),
                'types': properties.get('types'),
                'ids': properties.get('ids'),
                'sources': properties.get('sources'),
                'type': properties.get('type')
            }

            earthquake_data.append(earthquake)

        print("Records in Current Month:", len(features))
        print("Total Collected So Far:", len(earthquake_data))


#print(earthquake_data)
print(len(earthquake_data))

df = pd.DataFrame(earthquake_data)

print(df.head())
print(df.shape)
print(df.columns.tolist())

df['time'] = pd.to_datetime(df['time'], unit='ms')
df['updated'] = pd.to_datetime(df['updated'], unit='ms')

print(df[["time", "updated"]])
print(df.isnull().sum())
print(df.duplicated().sum())
print(df.describe())

import re

country_list = []

for x in df["place"]:
    if isinstance(x, str):
        result = re.search(r",\s*([^,]+)$", x)

        if result:
            country_list.append(result.group(1))
        else:
            country_list.append(None)
    else:
        country_list.append(None)

df['country'] = country_list

print(df["country"].isnull().sum())
print(df["country"].unique())
print(df["country"].value_counts())
print(df.isnull().sum().to_string())
print(df.dtypes.to_string())
print(df.describe())

print(df[["time", "mag", "place", "country"]].to_string(index=False))

#Cleaning the dataset
#1 dropping the null columns
df=df.dropna(axis=1,how='all')
#cleaning text fields
text_columns=[
    "magType",
    "status",
    "type",
    "net",
    "sources",
    "types"
]
for col in text_columns:
    df[col]=df[col].str.strip()
#verifying the cleaning
for col in text_columns:
    print(col,df[col].head(5).tolist())
#clean sources and types
for col in['sources','types']:
    df[col]=df[col].str.replace(r"\s*,\s*",",",regex=True).str.strip(",")
#verify
print(df[['sources','types']].head(10))
#numeric field cleaning
numeric_columns=['latitude',
               'longitude',
                'depth_km',
                'mag',
                'tsunami',
                'sig',
                'nst',
                'dmin',
                'rms',
                'gap'
]
for col in numeric_columns:
    df[col]=pd.to_numeric(df[col],errors='coerce')#coerce converts invalid val into NaN instead of producing an error
print(df[numeric_columns].dtypes)
#creating derived date columns
df['year']=df['time'].dt.year
df['month']=df['time'].dt.month
df['day']=df['time'].dt.day
df['day_of_week']=df['time'].dt.day_name()
#validating
print(df[['time','year','month','day','day_of_week']].head())
#creating shallow and deep earthquake flags
df['depth_category']='Intermediate' 
df.loc[df['depth_km']<70,'depth_category']='Shallow'
df.loc[df['depth_km']>300,'depth_category']='Deep'
#verificatin
print(df["depth_category"].value_counts())
#create strong earthquake flag
df['earthquake_strength']='Normal'
df.loc[df['mag']>=7.0,'earthquake_strength']='Strong'
print(df['earthquake_strength'].value_counts())
#checking updated dataframe
print(df.shape)
print(df[[
    'depth_km',
    'depth_category',
    'mag',
    'earthquake_strength'
]].head(10))
#checking length,duplicate values,shape
print("total earthquake records:", len(df))
print("DataFrame shape:",df.shape)
print("unique earthquake ids:", df['id'].nunique())
print("Duplicate IDs:", df['id'].duplicated().sum())
#1
print(df.isnull().sum())
#verifying the derived columns
print(df["depth_category"].value_counts())
print(df["earthquake_strength"].value_counts())
print(df.shape)
print(df.dtypes)
print(df[['id','time','place']].tail(10))
print('earliest date:',df['time'].min())
print('latest date:',df['time'].max())

# MySQL Database Connection
connection_url = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=3306,
    database=os.getenv("DB_NAME")
)
engine = create_engine(connection_url)

try:
    with engine.connect() as connection:
        print("MySQL Connection Successful!")
except Exception as e:
    print("MySQL Connection Failed:",e)
#uploading all the earthquake data to mysql
df.to_sql(
    name="earthquakes",
    con=engine,
    if_exists="replace",
    index=False,
    chunksize=1000
)
print("Earthquake Data uploaded Succcessfully!")
