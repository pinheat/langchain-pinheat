# Read the result

Both tools return a JSON string. `PinHeatGetScan` reads any scan by its id: free, and without a key, because a scan's id
works like its share link. The id is also the last part of a `pinheat.com/s/` link.

```python
import json
from langchain_pinheat import PinHeatGetScan

scan = json.loads(PinHeatGetScan().invoke({"scan_id": "9f8ae8f984144de3"}))
print(scan["top_3_share_pct"], scan["average_rank_where_found"])
```

This is that scan, shortened to two competitors:

```json
{
  "id": "9f8ae8f984144de3",
  "status": "done",
  "keyword": "pizza",
  "business": {
    "title": "Joe's Pizza",
    "address": "7 Carmine St, New York, NY 10014",
    "category": "Pizza restaurant",
    "rating": 4.4,
    "votes": 10838
  },
  "grid": "5x5",
  "spacing_km": 1,
  "points": 25,
  "answered": 25,
  "found": 11,
  "in_top_3": 0,
  "top_3_share_pct": 0,
  "average_rank_where_found": 29.7,
  "top_competitors": [
    {"title": "Quality Pizza Co. Hoboken", "points_in_top_3": 5, "average_rank": 1.8},
    {"title": "La Bianca Pizza", "points_in_top_3": 4, "average_rank": 1.5}
  ],
  "ranks": [
    [null, null, null, null, null],
    [36, 10, 21, null, null],
    [19, 10, 9, 54, null],
    [24, 31, 36, 77, null],
    [null, null, null, null, null]
  ],
  "ranked_to": 100,
  "report": "https://pinheat.com/s/9f8ae8f984144de3"
}
```

| Field | Meaning |
| --- | --- |
| `ranks` | One row per line of the grid, north to south, each row west to east. `null` means the business was not in the results checked at that point |
| `ranked_to` | How deep the results were checked |
| `points`, `answered`, `found` | Grid points, points with an answer, and points where the business was found |
| `in_top_3`, `top_3_share_pct` | Points where it ranks 1 to 3, and their share in percent |
| `average_rank_where_found` | Average over the points where it was found, so read it together with `found` |
| `top_competitors` | Who holds the top 3 most often, with the number of points and the average rank |
| `report` | The same scan as a map in the browser |
| `points_spent` | Only from `PinHeatRankScan`: what the scan cost |

A point that has no answer yet shows its state, such as `"queued"`, instead of a rank.

The [glossary](https://pinheat.com/local-seo-glossary) explains the usual names for these numbers, such as SoLV and ARP.
