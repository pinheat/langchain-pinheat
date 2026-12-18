"""Agent tools: run a geo-grid Google Maps rank scan, and read one."""

from __future__ import annotations

import json
import time
from typing import Literal

import httpx
from langchain_core.callbacks import CallbackManagerForToolRun
from langchain_core.tools import BaseTool, ToolException
from pydantic import BaseModel, Field, SecretStr

from langchain_pinheat._api import PinHeatError, request, resolve_key, summary


class PinHeatRankScanInput(BaseModel):
    business: str = Field(
        min_length=3, max_length=120, description="Business name and city, plus the street if it has several locations."
    )
    keyword: str = Field(
        min_length=2, max_length=80, description="The search a customer types, for example 'pizza' or 'emergency plumber'."
    )
    country: str = Field(
        default="US", pattern=r"^[A-Za-z]{2}$", description="Two-letter country code of the business, for example 'US'."
    )
    cid: str | None = Field(
        default=None,
        description="Google Maps id of the right business. Needed only when an earlier call answered with several matches.",
    )


class PinHeatGetScanInput(BaseModel):
    scan_id: str = Field(
        pattern=r"^[a-f0-9]{16}$", description="Scan id: 16 hex characters, also the last part of a pinheat.com/s/ link."
    )


class PinHeatRankScan(BaseTool):
    """Check where a business ranks on Google Maps from a grid of points around it.

    Each grid point is one Google Maps search and costs one PinHeat point: a 5x5 grid costs 25.
    The grid size is set here, not by the model, so an agent can't raise the price of a call.

    Setup:
        ``pip install langchain-pinheat`` and set ``PINHEAT_API_KEY``; get a key at https://pinheat.com/dashboard/api

    Instantiate:
        .. code-block:: python

            from langchain_pinheat import PinHeatRankScan

            tool = PinHeatRankScan(grid=5, spacing_km=1)

    Invoke:
        .. code-block:: python

            tool.invoke({"business": "Joe's Pizza 7 Carmine St New York", "keyword": "pizza", "country": "US"})
    """

    name: str = "pinheat_rank_scan"
    description: str = (
        "Checks where a business ranks on Google Maps for a search, from a grid of points around it. Returns the rank at "
        "every point, the share of points in the top 3 and the competitors that win instead. Each call costs the account "
        "points and takes 1 to 5 minutes, so call it once per business and search. If several businesses match the name, "
        "nothing is spent: it returns the matches, and you call again with the cid of the right one."
    )
    args_schema: type[BaseModel] = PinHeatRankScanInput
    handle_tool_error: bool = True

    api_key: SecretStr | None = None
    """PinHeat API key. Defaults to ``PINHEAT_API_KEY``."""
    grid: Literal[3, 5, 7, 9, 11, 13, 15] = 5
    """Points per side. A scan costs grid x grid points."""
    spacing_km: Literal[0.5, 1, 2, 3, 5] = 1
    """Distance between grid points."""
    max_wait: float = Field(default=300, ge=0)
    """Seconds to wait for the results. After that the tool returns what it has, with the scan id."""

    def _client(self) -> httpx.Client:
        return httpx.Client(timeout=90)

    def _run(
        self,
        business: str,
        keyword: str,
        country: str = "US",
        cid: str | None = None,
        run_manager: CallbackManagerForToolRun | None = None,
    ) -> str:
        try:
            key = resolve_key(self.api_key.get_secret_value() if self.api_key else None)
            with self._client() as client:
                found = request(
                    client, "POST", "/api/v1/places", api_key=key, json={"query": business, "country": country.upper()}
                )["places"]
                if not found:
                    raise ToolException("No such business on Google Maps. Check the name, city and country.")
                picked = [p for p in found if p["cid"] == cid] if cid else found
                if len(picked) != 1:
                    return json.dumps(
                        {
                            "needs": "Several businesses match. Nothing was spent. Call again with the cid of the right one.",
                            "matches": [{k: p.get(k) for k in ("cid", "title", "address", "category")} for p in found],
                        },
                        ensure_ascii=False,
                    )
                started = request(
                    client,
                    "POST",
                    "/api/v1/scans",
                    api_key=key,
                    json={"place": picked[0], "keyword": keyword, "grid": self.grid, "spacing_km": self.spacing_km},
                )
                scan = self._wait(client, started["id"])
        except PinHeatError as e:
            raise ToolException(str(e)) from e
        return json.dumps({**summary(scan), "points_spent": started["cost"]}, ensure_ascii=False)

    def _wait(self, client: httpx.Client, scan_id: str) -> dict:
        """Polls until the scan is done or ``max_wait`` is over. The points are spent, so one failed poll isn't fatal."""
        end = time.monotonic() + self.max_wait
        while True:
            try:
                scan = request(client, "GET", f"/api/v1/scans/{scan_id}")
                if scan["status"] == "done" or time.monotonic() >= end:
                    return scan
            except PinHeatError as e:
                if time.monotonic() >= end:
                    raise PinHeatError(f"Scan {scan_id} started, but its results couldn't be read yet: {e}") from e
            time.sleep(5)


class PinHeatGetScan(BaseTool):
    """Read a PinHeat scan by its id. Free, and works without an API key.

    Instantiate:
        .. code-block:: python

            from langchain_pinheat import PinHeatGetScan

            tool = PinHeatGetScan()

    Invoke:
        .. code-block:: python

            tool.invoke({"scan_id": "9f8ae8f984144de3"})
    """

    name: str = "pinheat_get_scan"
    description: str = (
        "Reads a PinHeat Google Maps rank scan by its id: the rank at every grid point, the share of points in the top 3 "
        "and the competitors that win instead. Free."
    )
    args_schema: type[BaseModel] = PinHeatGetScanInput
    handle_tool_error: bool = True

    def _client(self) -> httpx.Client:
        return httpx.Client(timeout=30)

    def _run(self, scan_id: str, run_manager: CallbackManagerForToolRun | None = None) -> str:
        try:
            with self._client() as client:
                return json.dumps(summary(request(client, "GET", f"/api/v1/scans/{scan_id}")), ensure_ascii=False)
        except PinHeatError as e:
            raise ToolException(str(e)) from e


__all__ = ["PinHeatGetScan", "PinHeatGetScanInput", "PinHeatRankScan", "PinHeatRankScanInput"]
