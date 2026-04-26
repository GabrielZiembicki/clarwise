from datetime import date
from typing import Union
from urllib.parse import quote

import pandas as pd
import requests

DEFAULT_BASE_URL = "https://api.clarwise.com"
_DateLike = Union[str, date]


class ClarwiseClient:
    def __init__(self, base_url: str = DEFAULT_BASE_URL):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()

    def list_datasets(self) -> pd.DataFrame:
        """List tables available in the Clarwise datalake.

        Returns:
            pandas DataFrame describing available tables.
        """
        response = self.session.get(
            f"{self.base_url}/v1/datasets",
            timeout=30,
        )
        response.raise_for_status()
        payload = response.json()
        return pd.DataFrame(payload["tables"])

    def get_dataset(
        self,
        table: str,
        start_date: _DateLike,
        end_date: _DateLike,
        limit: int = 100_000,
    ) -> pd.DataFrame:
        """Fetch a table slice from the Clarwise datalake.

        Args:
            table: Table name (e.g. "timeseries_15min").
            start_date: Inclusive start date, YYYY-MM-DD or date object.
            end_date: Inclusive end date, YYYY-MM-DD or date object.
            limit: Maximum rows to return (default 100 000).

        Returns:
            pandas DataFrame.
        """
        response = self.session.get(
            f"{self.base_url}/v1/datasets/{quote(table, safe='')}",
            params={
                "start_date": str(start_date),
                "end_date": str(end_date),
                "limit": limit,
            },
            timeout=120,
        )
        response.raise_for_status()
        payload = response.json()
        return pd.DataFrame(payload["data"])
