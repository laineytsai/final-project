"""Tests for the cleaning functions in scripts/cleaning.py."""

import numpy as np
import pandas as pd
import pytest

from scripts.cleaning import (
    source_columns,
    clean,
    drop_extra_columns,
    fill_source_zeros,
    filter_years,
    remove_aggregates,
    remove_duplicates,
    validate,
)


@pytest.fixture
def sample_df():
    """A tiny version of the raw data with one aggregate, one old year and one duplicate."""
    rows = [
        {"country": "Peru", "year": 2020, "iso_code": "PER", "co2": 10.0, "co2_per_capita": 0.3,
         "coal_co2": 1.0, "oil_co2": 6.0, "gas_co2": np.nan, "cement_co2": 3.0,
         "flaring_co2": np.nan, "other_industry_co2": np.nan, "gdp": 1.0},
        {"country": "Peru", "year": 2020, "iso_code": "PER", "co2": 10.0, "co2_per_capita": 0.3,
         "coal_co2": 1.0, "oil_co2": 6.0, "gas_co2": np.nan, "cement_co2": 3.0,
         "flaring_co2": np.nan, "other_industry_co2": np.nan, "gdp": 1.0},
        {"country": "Peru", "year": 1900, "iso_code": "PER", "co2": 0.5, "co2_per_capita": 0.1,
         "coal_co2": 0.5, "oil_co2": np.nan, "gas_co2": np.nan, "cement_co2": np.nan,
         "flaring_co2": np.nan, "other_industry_co2": np.nan, "gdp": 1.0},
        {"country": "World", "year": 2020, "iso_code": np.nan, "co2": 35000.0, "co2_per_capita": 4.5,
         "coal_co2": 14000.0, "oil_co2": 11000.0, "gas_co2": 7000.0, "cement_co2": 1500.0,
         "flaring_co2": 400.0, "other_industry_co2": 300.0, "gdp": 1.0},
        {"country": "Chad", "year": 2020, "iso_code": "TCD", "co2": np.nan, "co2_per_capita": np.nan,
         "coal_co2": np.nan, "oil_co2": np.nan, "gas_co2": np.nan, "cement_co2": np.nan,
         "flaring_co2": np.nan, "other_industry_co2": np.nan, "gdp": 1.0},
    ]
    return pd.DataFrame(rows)


def test_drop_extra_columns_removes_listed_columns(sample_df):
    result = drop_extra_columns(sample_df)
    assert "gdp" not in result.columns
    assert "co2" in result.columns


def test_remove_aggregates_drops_rows_without_iso_code(sample_df):
    result = remove_aggregates(sample_df)
    assert "World" not in result["country"].values
    assert result["iso_code"].notna().all()


def test_filter_years_keeps_1950_onward(sample_df):
    result = filter_years(sample_df)
    assert result["year"].min() >= 1950


def test_fill_source_zeros_only_where_co2_exists(sample_df):
    result = fill_source_zeros(sample_df)
    peru = result[(result["country"] == "Peru") & (result["year"] == 2020)].iloc[0]
    chad = result[result["country"] == "Chad"].iloc[0]
    assert peru["gas_co2"] == 0
    assert chad[source_columns].isna().all()


def test_remove_duplicates_keeps_one_row_per_country_year(sample_df):
    result = remove_duplicates(sample_df)
    assert not result.duplicated(subset=["country", "year"]).any()


def test_validate_rejects_negative_emissions(sample_df):
    df = clean(sample_df)
    df.loc[0, "co2"] = -1.0
    with pytest.raises(ValueError, match="negative"):
        validate(df)


def test_clean_runs_all_steps(sample_df):
    result = clean(sample_df)
    assert set(result["country"]) == {"Peru", "Chad"}
    assert len(result) == 2
