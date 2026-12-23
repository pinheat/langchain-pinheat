# langchain-pinheat

[LangChain](https://docs.langchain.com) tools for [PinHeat](https://pinheat.com), a geo-grid Google Maps rank tracker.
An agent can check where a business ranks on Google Maps from a grid of points around it, and read which competitors
win where it doesn't.

Guide: [pinheat.com/docs/langchain](https://pinheat.com/docs/langchain)

## Install

```bash
pip install langchain-pinheat
export PINHEAT_API_KEY="ph_live_..."
```

Create the key under [API keys](https://pinheat.com/dashboard/api) in the dashboard. New accounts get 100 free points,
enough for four 5×5 scans.

## Run a scan

```python
from langchain_pinheat import PinHeatRankScan

tool = PinHeatRankScan(grid=5, spacing_km=1)
print(tool.invoke({"business": "Joe's Pizza 7 Carmine St New York", "keyword": "pizza", "country": "US"}))
```

The answer is JSON: the rank at every grid point (north to south, west to east), the share of points in the top 3, the
competitors that hold the top 3 most often, and a link to the report.

- **Cost:** one point per grid point, so 5×5 costs 25. You set `grid` when you create the tool; the model can't change it.
  Searches that fail are refunded.
- **Several matches:** a chain needs its street in `business`. If the text still fits more than one business, nothing is spent. The tool returns the matches, and the
  agent calls again with the `cid` of the right one.
- **Time:** a scan takes 1 to 5 minutes. The tool waits up to `max_wait` seconds (300 by default), then returns what it has
  with the scan id.

## Read a scan

Free, and no key needed: a scan's id works like its share link.

```python
from langchain_pinheat import PinHeatGetScan

print(PinHeatGetScan().invoke({"scan_id": "9f8ae8f984144de3"}))
```

## In an agent

```python
from langchain.agents import create_agent
from langchain_pinheat import PinHeatGetScan, PinHeatRankScan

agent = create_agent("anthropic:claude-sonnet-5-5", tools=[PinHeatRankScan(grid=5), PinHeatGetScan()])
agent.invoke({"messages": [{"role": "user", "content": "Where does Joe's Pizza on Carmine St in New York rank for 'pizza', and who beats it?"}]})
```

| Option | Default | Values |
| --- | --- | --- |
| `api_key` | `PINHEAT_API_KEY` | Your PinHeat API key |
| `grid` | `5` | 3, 5, 7, 9, 11, 13, 15 points per side |
| `spacing_km` | `1` | 0.5, 1, 2, 3, 5 km between points |
| `max_wait` | `300` | Seconds to wait for results |

## About PinHeat

PinHeat is a Google Maps rank tracker (geo-grid) for agencies and local businesses: https://pinheat.com

- **White-label reports on every account, the free one included.** Your agency's name and logo go on the PDF and PNG of
  any scan and on the live page your client opens, in place of PinHeat's. That page's address stays pinheat.com.
  [White-label reports](https://pinheat.com/white-label-reports)
- **One-time packs, no subscription.** From $9 for 2,000 points, and points never expire. A 7×7 scan costs $0.14 to
  $0.22, depending on the pack. [Pricing](https://pinheat.com/pricing)
- **The same features on every pack:** grids from 3×3 to 15×15, ranks checked to #100, scheduled scans, CSV export,
  share links, API and MCP server.
- **Prospects:** up to 100 businesses in an area, with what each listing lacks, such as a website or reviews.
- **AI answers:** whether ChatGPT, Gemini and Google AI Mode name the business.
- **Free check without signup:** a 3×3 grid, 3 a day. [Free rank checker](https://pinheat.com/free-google-maps-rank-checker)

## License

MIT
