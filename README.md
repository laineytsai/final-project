# final-project

# CO2 Emissions Explorer

An interactive app for exploring how CO2 emissions have changed across countries since 1950, using Our World in Data's CO2 dataset. This project creates visualizations that can be used for discussions, learning, and curiosity about CO2 trends, their sources, and an easy visual component of how they have grown over time.

# Architecture
Streamlit (frontend) → FastAPI (backend) → SQLite (cleaned data), with a cache (TTL 600) in front of the database.

# features

1. Bubble Map that displays bubbles sized by CO2 of year and emission source (Maximus Vo)
2. Country Trend over Time chart that displays CO2 of chosen country as a line chart to see trend over time (Addison Henninger)
3. Emission Sources. Use picks country adn Year to see pie chart split of its emissions by source (Lainey Tsai)
4. Top Emitters table where User oicks a year and N and receives an exportable tabl of top N emitters (Huy Nguyen)


# Setup
1. Clone the repo and `cd` into it
2. Create and activate a virtual environment
3. `pip install -r requirements.txt`
4. Data exists in repo
5. Build the database: `python scripts/load_data.py`

# Running
1. Start the API: `uvicorn api.main:app --reload`
2. In a second terminal: `python -m streamlit run app/Home.py`

# Limitations
- Years before 1950 are excluded
- Some countries have no data for certain sources or years
