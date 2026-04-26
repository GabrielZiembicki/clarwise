"""Live integration tests against the real Clarwise API.

These are skipped by default. To run them:

    CLARWISE_RUN_INTEGRATION=1 pytest -m integration

Optionally override the endpoint with CLARWISE_BASE_URL (e.g. for staging).
"""

import os
from datetime import date, timedelta

import pandas as pd
import pytest

from clarwise import ClarwiseClient

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not os.getenv("CLARWISE_RUN_INTEGRATION"),
        reason="Set CLARWISE_RUN_INTEGRATION=1 to run live API tests",
    ),
]


@pytest.fixture(scope="module")
def client() -> ClarwiseClient:
    base_url = os.getenv("CLARWISE_BASE_URL")
    return ClarwiseClient(base_url) if base_url else ClarwiseClient()


def test_get_dataset_returns_recent_rows(client: ClarwiseClient) -> None:
    end = date.today()
    start = end - timedelta(days=2)

    df = client.get_dataset(
        table="timeseries_15min",
        start_date=start,
        end_date=end,
        limit=10,
    )

    assert isinstance(df, pd.DataFrame)
    assert not df.empty
    assert "date" in df.columns


def test_list_datasets_returns_catalog(client: ClarwiseClient) -> None:
    df = client.list_datasets()

    assert isinstance(df, pd.DataFrame)
    assert not df.empty
    assert {"table", "description", "date_column"}.issubset(df.columns)
