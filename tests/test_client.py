from datetime import date

import pandas as pd
import pytest
import responses
from requests.exceptions import HTTPError

from clarwise import ClarwiseClient
from clarwise.client import DEFAULT_BASE_URL


@pytest.fixture
def sample_payload():
    return {
        "count": 2,
        "table": "timeseries_15min",
        "start_date": "2024-01-01",
        "end_date": "2024-01-02",
        "data": [
            {"date": "2024-01-01", "rce": 250.5, "wind_generation_mw": 1200.0},
            {"date": "2024-01-02", "rce": 310.0, "wind_generation_mw": 800.0},
        ],
    }


def test_default_base_url():
    assert ClarwiseClient().base_url == "https://api.clarwise.com"


def test_base_url_trailing_slash_stripped():
    assert (
        ClarwiseClient("https://api.clarwise.com/").base_url
        == "https://api.clarwise.com"
    )


@responses.activate
def test_get_dataset_returns_dataframe(sample_payload):
    responses.get(
        f"{DEFAULT_BASE_URL}/v1/datasets/timeseries_15min",
        json=sample_payload,
        status=200,
    )

    df = ClarwiseClient().get_dataset(
        table="timeseries_15min",
        start_date="2024-01-01",
        end_date="2024-01-02",
    )

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert list(df.columns) == ["date", "rce", "wind_generation_mw"]
    assert df.iloc[0]["rce"] == 250.5


@responses.activate
def test_get_dataset_sends_expected_query_params(sample_payload):
    responses.get(
        f"{DEFAULT_BASE_URL}/v1/datasets/timeseries_15min",
        json=sample_payload,
        status=200,
    )

    ClarwiseClient().get_dataset(
        table="timeseries_15min",
        start_date="2024-01-01",
        end_date="2024-01-02",
        limit=500,
    )

    sent = responses.calls[0].request
    assert sent.url.startswith(
        f"{DEFAULT_BASE_URL}/v1/datasets/timeseries_15min?"
    )
    params = dict(p.split("=", 1) for p in sent.url.split("?", 1)[1].split("&"))
    assert params == {
        "start_date": "2024-01-01",
        "end_date": "2024-01-02",
        "limit": "500",
    }


@responses.activate
def test_get_dataset_accepts_date_objects(sample_payload):
    responses.get(
        f"{DEFAULT_BASE_URL}/v1/datasets/timeseries_15min",
        json=sample_payload,
        status=200,
    )

    ClarwiseClient().get_dataset(
        table="timeseries_15min",
        start_date=date(2024, 1, 1),
        end_date=date(2024, 1, 2),
    )

    sent_url = responses.calls[0].request.url
    assert "start_date=2024-01-01" in sent_url
    assert "end_date=2024-01-02" in sent_url


@responses.activate
def test_get_dataset_url_encodes_table_name(sample_payload):
    responses.get(
        f"{DEFAULT_BASE_URL}/v1/datasets/odd%2Ftable",
        json=sample_payload,
        status=200,
    )

    ClarwiseClient().get_dataset(
        table="odd/table",
        start_date="2024-01-01",
        end_date="2024-01-02",
    )

    assert responses.calls[0].request.url.startswith(
        f"{DEFAULT_BASE_URL}/v1/datasets/odd%2Ftable?"
    )


@responses.activate
def test_get_dataset_raises_on_http_error():
    responses.get(
        f"{DEFAULT_BASE_URL}/v1/datasets/bad%20table",
        json={"detail": "Invalid table"},
        status=400,
    )

    with pytest.raises(HTTPError):
        ClarwiseClient().get_dataset(
            table="bad table",
            start_date="2024-01-01",
            end_date="2024-01-02",
        )


@responses.activate
def test_list_datasets_returns_dataframe():
    responses.get(
        f"{DEFAULT_BASE_URL}/v1/datasets",
        json={
            "count": 2,
            "tables": [
                {"database": "prd-public-system_state", "table": "timeseries_15min"},
                {"database": "prd-public-system_state", "table": "timeseries_1h"},
            ],
        },
        status=200,
    )

    df = ClarwiseClient().list_datasets()

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert list(df.columns) == ["database", "table"]


@responses.activate
def test_list_datasets_sends_no_query_params():
    responses.get(
        f"{DEFAULT_BASE_URL}/v1/datasets",
        json={"count": 0, "tables": []},
        status=200,
    )

    ClarwiseClient().list_datasets()

    assert "?" not in responses.calls[0].request.url


@responses.activate
def test_get_dataset_empty_result():
    responses.get(
        f"{DEFAULT_BASE_URL}/v1/datasets/t",
        json={"count": 0, "data": []},
        status=200,
    )

    df = ClarwiseClient().get_dataset(
        table="t",
        start_date="2024-01-01",
        end_date="2024-01-02",
    )

    assert isinstance(df, pd.DataFrame)
    assert df.empty
