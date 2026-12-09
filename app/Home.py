"""landing page for CO2 emissions explorer
to run 
python -m streamlit run app/Home.py"""

import logging
import requests
import streamlit as st
import pandas as pd
import plotly.express as px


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

select_feature = st.sidebar.selectbox(
    "Select Feature", 
    ["Bubble map", "Country trend over time", "Emission sources", "Top emitters"])

if select_feature == "Country trend over time":
    st.subheader('Country Trend Over Time')
    country_names = [x['country'] for x in countries]
    country = st.selectbox('Choose a Country', country_names)

    try:
        records = fetch_records('/co2_by_country', {'country': country})
    except requests.RequestException as error:
        logger.warning(f"Cannot retrieve co2 by country: {error}")
        st.error("Cannot load co2 data. Check that the API is running.")
        st.stop()

    if all(co2 is None for co2 in [x['co2'] for x in records]):
        st.info("no co2 data is available for this country")
    else:
        st.line_chart(records, x='year', y='co2')
        logger.info('displayed yearly co2 by country')


if select_feature == "Top emitters":
    st.subheader('Top Emmitters') 
    year_lst = list(range(years['min_year'], years['max_year'] + 1))
    select_year = st.selectbox('Choose a Year', year_lst) 
    select_n_countries = st.number_input('Select number of countries', value=5, min_value=1, max_value=len(countries)) 
    
    try: 
        records = fetch_records('/co2_by_year', {'year': select_year}) 
    except requests.RequestException as error:
        logger.warning(f"Cannot retrieve co2 by year: {error}")
        st.error("Cannot load co2 data. Check that the API is running.")
        st.stop()

    if all(co2 is None for co2 in [x['co2'] for x in records]):
        st.info("no co2 data is available for this year")
    else:
        st.dataframe(records[:select_n_countries])
        logger.info('created exportable table of top n countries co2 by year')

if select_feature == "Bubble map":
    st.subheader('Global CO2 Emissions by Source')

    year_lst = list(range(years['min_year'], years['max_year'] +1))
    col1, col2 = st.columns(2)

    with col1:
        map_year = st.selectbox('Choose a year', year_lst, index=len(year_lst) - 1, key='map_year')
    with col2:
        map_source = st.selectbox('Choose an emission Source', 
                                  ['total', 'coal', 'oil', 'gas', 'cement', 'flaring'],
                                  key='map_source')
    try:
        records = fetch_records('/co2_map', {'year': map_year, 'source': map_source})
    except requests.RequestException as error:
        logger.warning(f"cannot retrieve co2 map data: {error}")
        st.error("cannot laod co2 data, check that API is running")
        st.stop()

    if not records:
        st.info(f"no {map_source} co2 data is available for {map_year}")
    else:
        df = pd.DataFrame(records)
        fig = px.scatter_geo(
            df,
            locations = 'iso_code',
            size = 'co2',
            hover_name='country',
            hover_data={'co2': ':,.1f', 'iso_code': False},
            projection='mercator',
            size_max=50,
        )
        fig.update_geos(
            showcountries=True,
            countrycolor='gray',
            showcoastlines=True,
            coastlinecolor='gray',
            showland=True,
            landcolor='#f0f0f0',
            showframe=False,
            lataxis_range=[-58, 85],
        )
        
        fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=500, dragmode='pan',)
        st.plotly_chart(fig, config={'scrollZoom': True, 'displayModeBar': True})
        logger.info(f'displayed bubble map for {map_source} co2 in {map_year}')


if select_feature == "Emission sources":
    st.subheader("Emission Sources")

    country_names = [dct["country"] for dct in countries]
    year_lst = list(range(years["min_year"], years["max_year"] + 1))
    col1, col2 = st.columns(2)

    with col1:
        pie_country = st.selectbox("Choose a country", country_names, key="pie_country")
    with col2:
        pie_year = st.selectbox("Choose a year", year_lst, index=len(year_lst)-1, key="pie_year")

    try:
        records = fetch_records("/emission_sources", {"country": pie_country, "year": pie_year})
    except requests.HTTPError as error:
        if error.response is not None and error.response.status_code == 404:
            st.info(f"no data is available for {pie_country} in {pie_year}")
        else:
            logger.warning(f"cannot retrieve emission sources: {error}")
            st.error("cannot load emission source data, check that API is running")
            st.stop()

    except requests.RequestException as error:
        logger.warning(f"cannot retrieve emission sources: {error}")
        st.error("cannot load emission source data, check that API is running")
        st.stop()

    if not records:
        st.info(f"no emission source data is available for {pie_country} in {pie_year}")
    else:
        df = pd.DataFrame(records)
        fig = px.pie(df, names="source", values="co2", hole=0)
        fig.update_traces(textinfo='percent+label', hovertemplate='%{label}: %{value:,.1f} Mt<extra></extra>')
        st.plotly_chart(fig)
        st.caption("Emissions are in million tonnes of CO2.")
        logger.info(f'displayed emission sources pie chart for {pie_country} in {pie_year}')
