# Run a scan

`PinHeatRankScan` finds the business on Google Maps, runs the same search from every point of a grid around it, and
returns the ranks as JSON.

```python
from langchain_pinheat import PinHeatRankScan

tool = PinHeatRankScan(grid=5, spacing_km=1)
tool.invoke({"business": "Joe's Pizza 7 Carmine St New York", "keyword": "pizza", "country": "US"})
```

## Settings you choose

You set these when you create the tool. The model can't change them, so an agent can't raise the price of a call.

| Setting | Default | Values |
| --- | --- | --- |
| `api_key` | `PINHEAT_API_KEY` | Your PinHeat API key |
| `grid` | `5` | 3, 5, 7, 9, 11, 13 or 15 points per side |
| `spacing_km` | `1` | 0.5, 1, 2, 3 or 5 km between points |
| `max_wait` | `300` | Seconds to wait for the result |

## Inputs the model fills in

| Input | Required | What it is |
| --- | --- | --- |
| `business` | yes | Name and city, plus the street if it has several locations |
| `keyword` | yes | The search a customer types, such as "emergency plumber" |
| `country` | no | Two-letter country code. Default `US` |
| `cid` | no | Google Maps id of the right business, after an answer with several matches |

## What it costs

Each grid point is one Google Maps search and costs one point. Searches that fail are refunded.

| Grid | Points |
| --- | --- |
| 3×3 | 9 |
| 5×5 | 25 |
| 7×7 | 49 |
| 9×9 | 81 |
| 11×11 | 121 |
| 13×13 | 169 |
| 15×15 | 225 |

Points come in one-time packs and don't expire: see [pricing](https://pinheat.com/pricing).

## Several businesses with the same name

If the text fits more than one business, nothing is spent. The tool returns the matches:

```json
{
  "needs": "Several businesses match. Nothing was spent. Call again with the cid of the right one.",
  "matches": [{"cid": "...", "title": "...", "address": "...", "category": "..."}]
}
```

The agent then calls the tool again with the `cid` of the right one. For a chain, put the street in `business` to avoid
the extra step.

## How long it takes

A scan takes 1 to 5 minutes. The tool waits up to `max_wait` seconds, then returns what it has, with `status` and the
scan `id`. Read the rest later with [`PinHeatGetScan`](result.md).

## Choosing a grid

With 1 km between points, a 3×3 grid covers 2 by 2 km and a 7×7 grid covers 6 by 6 km. Choose the area your customers
come from. PinHeat's [radius study](https://pinheat.com/google-maps-ranking-radius-study) measured how
ranks change with distance for 500 US businesses.
