"""fastAPI app for the c02 emissions visualizer aye aye aye
note: to run do this in terminal:
python -m uvicorn api.main:app --reload

then open http://127.0.0.1:8000/docs
good luck
"""

import logging

from fastapi import FastAPI, HTTPException

from api.database import TABLE_NAME, query
from api.cache import cache


logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)-8s %(name)s - %(message)s",
    datefmt="%H:%M:%S",
)

logger = logging.getLogger(__name__)

app = FastAPI(title="CO2 emissions explorer API")


SOURCES = {
    'total': 'co2',
    'coal': 'coal_co2',
    'oil': 'oil_co2',
    'gas': 'gas_co2',
    'cement': 'cement_co2',
    'flaring': 'flaring_co2',
}
#in this file all of the groups features will be registered here

@app.get("/health")
def health():
    """checks that the server is running"""
    return {"status": "ok"}


@app.get("/countries", response_model=list[dict])
def get_countries():
    """list every country ind atabase for dropdowns"""
    cached = cache.get("/countries")
    if cached is not None:
        return cached
    try:
        rows = query(
            f"SELECT DISTINCT country, iso_code FROM {TABLE_NAME} ORDER BY country"
        )
    except FileNotFoundError as error:
        logger.error(error)
        raise HTTPException(status_code=500, detail="database not foudn on the server")
    cache.set("/countries", None, rows)
    logger.info(f"returned {len(rows)} countries")
    return rows

@app.get("/years")
def get_year_range():
    """returns first and last year in data for streamlit sliders for visualizations"""
    cached = cache.get("/years")
    if cached is not None:
            return cached
    try:
        rows = query(f"SELECT MIN(year) AS min_year, MAX(year) AS max_year FROM {TABLE_NAME}")
    except FileNotFoundError as error:
        logger.error(error)
        raise HTTPException(status_code=500, detail="database not found on the server")
    cache.set("/years", None, rows[0])
    return rows[0]

@app.get('/co2_by_country')
def get_co2_by_country(country):
    '''returns the co2 for every year in the given country'''
    cached = cache.get('/co2_by_country', {'country': country})
    if cached is not None:
        return cached
    try:
        rows = query(f'select year, co2 from {TABLE_NAME} where country = ? order by year', (country,))
    except FileNotFoundError as error:
        logger.error(error)
        raise HTTPException(status_code=500, detail="database not found on the server")
    cache.set('/co2_by_country', {'country': country}, rows)
    return rows

@app.get('/co2_by_year') 
def get_co2_by_year(year): 
    '''returns the co2 for every country in the given year''' 
    cached = cache.get('/co2_by_year', {'year': year}) 
    if cached is not None: 
        return cached 
    try: 
        rows = query(f'select country, co2 from {TABLE_NAME} where year = ? order by co2 desc', (year,)) 
    except FileNotFoundError as error: 
        logger.error(error) 
        raise HTTPException(status_code=500, detail="database not found on the server") 
    cache.set('/co2_by_year', {'year': year}, rows) 
    return rows 


#MAX BUBBLE MAP ENDPOINT

@app.get('/co2_map')
def get_co2_map(year:int, source: str = 'total'):
    """returns each country iso code and co2 from given source in given year"""
    if source not in SOURCES:
        raise HTTPException(status_code=400, detail="source must be one of {list(SOURCES)}")

    params = {'year': year, 'source': source}
    cached = cache.get('/co2_map', params)
    if cached is not None:
        return cached

    column = SOURCES[source]
    try:
        rows = query(
            f'select country, iso_code, {column} as co2 from {TABLE_NAME} '
            f'where year = ? and {column} is not null order by co2 desc',
            (year,),
        )
    except FileNotFoundError as error:
        logger.error(error)
        raise HTTPException(status_code=500, detail="database not found on server")

    cache.set('/co2_map', params, rows)
    return rows


# LAINEY PIE CHART ENDPOINT
PIE_SOURCES = {
    "coal_co2": "Coal",
    "oil_co2": "Oil",
    "gas_co2": "Gas",
    "cement_co2": "Cement",
    "flaring_co2": "Flaring",
    "other_industry_co2": "Other industry"
}

@app.get("/emission_sources")
def get_emission_sources(country: str, year: int):
    """returns co2 from each emission source for a given country and year"""
    params = {"country": country, "year": year}
    cached = cache.get("/emission_sources", params)
    if cached is not None:
        return cached

    columns = ", ".join(PIE_SOURCES)
    try:
        rows = query(f"select {columns} from {TABLE_NAME} where country = ? and year = ?", (country, year))
    except FileNotFoundError as error:
        logger.error(error)
        raise HTTPException(status_code=500, detail="database not found on server")

    if not rows:
        logger.warning(f"no row for country={country}, year={year}")
        raise HTTPException(status_code=404, detail=f"no data for {country} in {year}")

    row = rows[0]
    sources = [
        {"source": label, "co2": row[column]}
        for column, label in PIE_SOURCES.items()
        if row[column] is not None and row[column] > 0
    ]
    cache.set("/emission_sources", params, sources)
    logger.info(f"returned {len(sources)} emission sources for {country} in {year}")
    return sources

