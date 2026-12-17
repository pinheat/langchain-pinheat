import json

import httpx
import pytest
from langchain_tests.unit_tests import ToolsUnitTests

from langchain_pinheat import PinHeatGetScan, PinHeatRankScan

A = {"cid": "11111", "title": "Joe's Pizza", "address": "7 Carmine St", "category": "Pizza restaurant", "lat": 40.7, "lng": -74.0}
B = {**A, "cid": "22222", "address": "1 Other St"}
SCAN_ID = "9f8ae8f984144de3"


def scan(status="done"):
    states = ["done"] * 9 if status == "done" else ["done"] * 8 + ["queued"]
    return {
        "id": SCAN_ID, "status": status, "keyword": "pizza", "n": 3, "km": 1, "depth": 100,
        "place": {**A, "rating": 4.4, "votes": 10838},
        "points": [{"rank": None if i == 0 else i, "state": s, "top": []} for i, s in enumerate(states)],
        "metrics": {
            "total": 9, "done": 9, "found": 8, "top3": 3, "arp": 4.5, "atrp": 15.2, "solv": 33.333,
            "rivals": [{"cid": "3", "title": "La Bianca", "n": 4, "avg": 1.54}],
        },
    }


class Api:
    """Stands in for pinheat.com and records what it was asked."""

    def __init__(self, places=(A,), scans=None, refuse=None):
        self.places, self.scans, self.refuse, self.seen = list(places), list(scans or [scan()]), refuse, []

    def __call__(self, req: httpx.Request) -> httpx.Response:
        self.seen.append((req.method, req.url.path, json.loads(req.content) if req.content else None, req.headers.get("authorization")))
        if req.url.path == "/api/v1/places":
            return httpx.Response(200, json={"places": self.places})
        if req.method == "POST":
            return self.refuse or httpx.Response(201, json={"id": SCAN_ID, "cost": 9, "failed": 0})
        answer = self.scans.pop(0) if len(self.scans) > 1 else self.scans[0]
        return answer if isinstance(answer, httpx.Response) else httpx.Response(200, json=answer)

    def started(self):
        return [s for s in self.seen if s[:2] == ("POST", "/api/v1/scans")]


@pytest.fixture
def wire(monkeypatch):
    monkeypatch.setattr("langchain_pinheat.tools.time.sleep", lambda _: None)

    def go(api, cls=PinHeatRankScan, **kw):
        monkeypatch.setattr(cls, "_client", lambda self: httpx.Client(transport=httpx.MockTransport(api)))
        return cls(**kw)

    return go


def test_scan_waits_and_sums_up(wire):
    api = Api(scans=[scan("running"), httpx.Response(502, json={"error": "try later"}), scan()])
    out = json.loads(wire(api, api_key="ph_live_x", grid=3).invoke({"business": "Joe's Pizza", "keyword": "pizza", "country": "us"}))
    assert (out["status"], out["points_spent"], out["in_top_3"], out["top_3_share_pct"]) == ("done", 9, 3, 33.3)
    assert out["ranks"] == [[None, 1, 2], [3, 4, 5], [6, 7, 8]]
    assert out["top_competitors"] == [{"title": "La Bianca", "points_in_top_3": 4, "average_rank": 1.5}]
    assert api.seen[0][2] == {"query": "Joe's Pizza", "country": "US"} and api.seen[0][3] == "Bearer ph_live_x"
    assert api.started()[0][2] == {"place": A, "keyword": "pizza", "grid": 3, "spacing_km": 1}


def test_several_matches_spend_nothing_until_one_is_picked(wire):
    api = Api(places=[A, B])
    tool = wire(api, api_key="k")
    ask = {"business": "Joe's Pizza", "keyword": "pizza"}
    assert [m["cid"] for m in json.loads(tool.invoke(ask))["matches"]] == ["11111", "22222"]
    assert "matches" in json.loads(tool.invoke({**ask, "cid": "99999"}))  # an id that isn't among them
    assert not api.started()
    tool.invoke({**ask, "cid": "22222"})
    assert len(api.started()) == 1 and api.started()[0][2]["place"] == B


def test_refusals_come_back_as_the_apis_own_words(wire, monkeypatch):
    ask = {"business": "Joe's Pizza", "keyword": "pizza"}
    broke = httpx.Response(402, json={"error": "This scan needs 25 points. Top up to run it."})
    assert wire(Api(refuse=broke), api_key="k").invoke(ask) == "This scan needs 25 points. Top up to run it."
    assert wire(Api(refuse=httpx.Response(502, text="<html>")), api_key="k").invoke(ask) == "PinHeat answered HTTP 502."
    assert "No such business" in wire(Api(places=[]), api_key="k").invoke(ask)
    monkeypatch.delenv("PINHEAT_API_KEY", raising=False)
    assert "PINHEAT_API_KEY" in wire(Api()).invoke(ask)


def test_gives_up_waiting_but_keeps_the_scan_id(wire):
    out = json.loads(wire(Api(scans=[scan("running")]), api_key="k", max_wait=0).invoke({"business": "Joe's Pizza", "keyword": "pizza"}))
    assert (out["status"], out["id"], out["ranks"][2][2]) == ("running", SCAN_ID, "queued")


def test_get_scan_needs_no_key(wire):
    api = Api()
    out = json.loads(wire(api, PinHeatGetScan).invoke({"scan_id": SCAN_ID}))
    assert out["report"] == f"https://pinheat.com/s/{SCAN_ID}" and api.seen[0][3] is None


class TestRankScanStandard(ToolsUnitTests):
    tool_constructor = PinHeatRankScan
    tool_constructor_params = {"api_key": "ph_live_test"}
    tool_invoke_params_example = {"business": "Joe's Pizza 7 Carmine St New York", "keyword": "pizza", "country": "US"}


class TestGetScanStandard(ToolsUnitTests):
    tool_constructor = PinHeatGetScan
    tool_constructor_params = {}
    tool_invoke_params_example = {"scan_id": SCAN_ID}
