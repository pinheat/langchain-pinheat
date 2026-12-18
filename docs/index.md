# langchain-pinheat

Two [LangChain](https://docs.langchain.com) tools for [PinHeat](https://pinheat.com), a geo-grid Google Maps rank
tracker. An agent can check where a business ranks on Google Maps from a grid of points around it, and read which
competitors win where it doesn't.

| Tool | What it does | Cost |
| --- | --- | --- |
| `PinHeatRankScan` | Runs a scan and waits for the result | One point per grid point: 5×5 is 25 |
| `PinHeatGetScan` | Reads a scan by its id | Free, no key needed |

## Install

```bash
pip install langchain-pinheat
```

It needs Python 3.10 or later and installs `langchain-core` and `httpx`.

## Get an API key

1. [Create an account](https://pinheat.com/signup). New accounts get 100 free points, enough for four 5×5 scans.
2. Create a key under [API keys](https://pinheat.com/dashboard/api). It starts with `ph_live_`.
3. Set it in your environment:

```bash
export PINHEAT_API_KEY="ph_live_..."
```

The key can spend your points, so keep it out of your code.

## Read a scan first

This works without a key and costs nothing:

```python
from langchain_pinheat import PinHeatGetScan

print(PinHeatGetScan().invoke({"scan_id": "9f8ae8f984144de3"}))
```

It reads a public scan for "pizza" around Joe's Pizza on Carmine Street in New York. [Read the result](result.md)
explains every field.

## Run your own

```python
from langchain_pinheat import PinHeatRankScan

tool = PinHeatRankScan(grid=5, spacing_km=1)
print(tool.invoke({"business": "Joe's Pizza 7 Carmine St New York", "keyword": "pizza", "country": "US"}))
```

## More

- [PinHeat's LangChain guide](https://pinheat.com/docs/langchain)
- [REST API](https://pinheat.com/docs/api), which the tools call
- [Source on GitHub](https://github.com/pinheat/langchain-pinheat), MIT license
