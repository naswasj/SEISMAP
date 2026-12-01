# SEISMAP

SEISMAP is a Python-based web application for processing and visualizing earthquake catalog data in Indonesia using Generic Mapping Tools (GMT).

## Features

- Upload earthquake catalog data from BMKG and USGS.
- Process and clean earthquake catalog data.
- Calculate earthquake catalog statistics.
- Visualize earthquake epicenter distribution.
- Visualize earthquake magnitude distribution.
- Visualize earthquake depth distribution.
- Customize the map region.
- Export maps, processed data, and PDF reports.

## Technologies

- Python 3.12
- Streamlit
- Pandas
- NumPy
- Matplotlib
- ReportLab
- Generic Mapping Tools (GMT)

## Data Sources

- BMKG Earthquake Catalog
- USGS Earthquake Catalog

## Installation

Install the required Python packages:

pip install -r requirements.txt

Install Generic Mapping Tools (GMT) and its required coastline datasets.

## Run the Application

streamlit run app.py

## Project Structure

SEISMAP/
├── app.py
├── config/
├── modules/
├── pages/
├── assets/
├── data/
├── outputs/
├── requirements.txt
├── packages.txt
└── README.md

## Author

SEISMAP - Earthquake Catalog Processing and Visualization Application.
