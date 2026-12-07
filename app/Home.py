"""landing page for CO2 emissions explorer
to run 
python -m streamlit run app/Home.py"""

import logging
import requests
import streamlit as st

from api_client import fetch_records

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s - %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

st.set_page_config(page_title="CO2 Emissions Explorer", layout= "wide")

@st.cache_data(ttl=600)
def load_overview():
    """fetch country list and year range once, then reuse them because cache"""
    countries = fetch_records("/countries")
    years = fetch_records("/years")
    return countries, years


st.title("CO2 Emissions Explorers")
st.write(
    "Explores how Carbon Dioxide missions and metrics have changed across countries sicne 1950, "
    "using data from Our World in Data"
)

try:
    countries, years = load_overview()
except requests.RequestException as error:
    logger.warning(f"Cannot reach the API: {error}")
    st.error("cannot load data")
    st.stop()

col1, col2 = st.columns(2)
col1.metric("Countries", len(countries))
col2.metric("Years covered", f"{years['min_year']}–{years['max_year']}")

st.subheader("Features")
st.write("Use the sidebar to open each feature:")
st.markdown(
    "- **Bubble map:** emissions by country for a chosen year and source\n"
    "- **Country trend over time:** a specific country's CO2 emissions from 1950 to today\n"
    "- **Emission sources:** a country's emissions split by coal, oil, gas and more\n"
    "- **Top emitters:** the top N countries for a chosen year, exportable as CSV"
)
st.caption("Emissions are in million tonnes of CO2.")

logger.info(f"Displayed home page: countries={len(countries)}")
