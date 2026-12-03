"""All of the cleaning and validation functions for the OWID CO2 Dataset :3 
 - All of the functions below will take in a dataframe and return a new dataframe. This is so steps
      can we tested on their own and chained together when loading in load_data.py for SQLite
"""

import logging
import pandas as pd

logger = logging.getLogger(__name__)

#this variable sets the boundary for which we include/exclude rows for data entries moving forward
START_YEAR = 1950


#when planning our features, our dataset provided columns that we don't need for the implementation
#So for cleanliness. BYE BYE COLUMNS!
drop_columns = [
    "gdp",
    "cement_co2_per_capita",
    "co2_including_luc",
    "co2_including_luc_growth_abs",
    "co2_including_luc_growth_prct",
    "co2_including_luc_per_capita",
    "co2_including_luc_per_gdp",
    "co2_including_luc_per_unit_energy",
    "co2_per_gdp",
    "co2_per_unit_energy",
    "coal_co2_per_capita",
    "consumption_co2_per_capita",
    "consumption_co2_per_gdp",
    "cumulative_cement_co2",
    "cumulative_co2_including_luc",
    "cumulative_coal_co2",
    "cumulative_flaring_co2",
    "cumulative_gas_co2",
    "cumulative_luc_co2",
    "cumulative_oil_co2",
    "cumulative_other_co2",
    "energy_per_capita",
    "energy_per_gdp",
    "flaring_co2_per_capita",
    "gas_co2_per_capita",
    "ghg_excluding_lucf_per_capita",
    "ghg_per_capita",
    "land_use_change_co2_per_capita",
    "methane_per_capita",
    "nitrous_oxide_per_capita",
    "oil_co2_per_capita",
    "other_co2_per_capita",
    "primary_energy_consumption",
    "share_global_cumulative_cement_co2",
    "share_global_cumulative_co2",
    "share_global_cumulative_co2_including_luc",
    "share_global_cumulative_coal_co2",
    "share_global_cumulative_flaring_co2",
    "share_global_cumulative_gas_co2",
    "share_global_cumulative_luc_co2",
    "share_global_cumulative_oil_co2",
    "share_global_cumulative_other_co2",
    "total_ghg_excluding_lucf",
    "consumption_co2",
    "trade_co2",
    "trade_co2_share",
]

#for bubble map and pie chart, we are working with emission sources for co2 total
# a blank value means that source contirbuted nothing

source_columns = [
    "coal_co2",
    "oil_co2",
    "gas_co2",
    "cement_co2",
    "flaring_co2",
    "other_industry_co2",
]

required_columns = ["country", "year", "iso_code", "co2", "co2_per_capita"] + source_columns

def load_data(filepath):
    """reads the raw CSV file and double checks that required columns are there"""
    df = pd.read_csv(filepath)
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValueError(f"Raw data is missing required columns: {missing}")
    logger.info(f"Loaded raw file: {filepath} ({len(df)} rows)")
    return df

def drop_extra_columns(df, columns = drop_columns):
    """removes the columns our features don't use"""
    not_found = [col for col in columns if col not in df.columns]

    if not_found:
        logger.warning(f"Columns to drop were not found: {not_found}")

    result = df.drop(columns = [col for col in columns if col in df.columns])
    logger.info(f"dropped columns: before={len(df.columns)}, after = {len(result.columns)}")
    return result

def remove_aggregates(df):
    """removes nations such as 'asia,' 'africa,' etc. from data
    aggregates such as world, continents, income groups or (GCP) dupes that 
    have no iso_code"""

    result = df[df["iso_code"].notna()].copy()
    removed = sorted(set(df["country"]) - set(result["country"]))

    logger.info(f"removed {len(removed)} aggregate points: {removed}")
    return result

def filter_years(df, start_year = START_YEAR):
    """keeps rows from start_year (1950) onward to prevent missing value and data analysis later"""

    result = df[df["year"] >=start_year].copy()
    logger.info(f"filteres years >={start_year}: before = {len(df)}, after={len(result)}")

    return result

def fill_source_zeros(df, columns = source_columns):
    """for black emission sources, fill as 0 but for where total co2 exists
    
    if co2 is missing, or whole row has no data, so all sources stay blank. NO FAKE
    """

    result = df.copy()
    has_total = result["co2"].notna()
    filled = int(result.loc[has_total, columns].isna().sum().sum())
    result.loc[has_total, columns] = result.loc[has_total, columns].fillna(0)
    logger.info(f"filled {filled} blank source values with 0")
    return result

def remove_duplicates(df):
    """keep one row per country and year"""

    result = df.drop_duplicates(subset=["country", "year"]).reset_index(drop=True)
    logger.info(f"removed duplicates: {len(df) - len(result)}")
    return result

def validate(df, start_year=START_YEAR):
    """check cleaned data and raise value error if anything broke"""

    problems = []
    if df[["country", "year", "iso_code"]].isna().any().any():
        problems.append("country, year or iso_code has blank values")
    if (df["year"] < start_year).any():
        problems.append(f"years before {start_year} remain")
    if df.duplicated(subset=["country", "year"]).any():
        problems.append("duplicate country-year rows remain")

    numeric = ["co2"] + source_columns
    if (df[numeric] < 0).any().any():
        problems.append("negative emission values found")

    if problems:
        raise ValueError("validation failed: " + "; ".join(problems))

    missing_co2 = int(df["co2"].isna().sum())
    logger.info(
        f"Validation passed: rows={len(df)}, countries={df['country'].nunique()}, "
        f"rows without co2={missing_co2}"
    )
    return True


def clean(df):
    """run every cleaning step in order"""
    df = drop_extra_columns(df)
    df = remove_aggregates(df)
    df = filter_years(df)
    df = fill_source_zeros(df)
    df = remove_duplicates(df)
    validate(df)
    return df
