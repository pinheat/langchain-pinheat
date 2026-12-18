# Use it in an agent

```python
from langchain.agents import create_agent
from langchain_pinheat import PinHeatGetScan, PinHeatRankScan

agent = create_agent(
    "anthropic:claude-sonnet-5-5",
    tools=[PinHeatRankScan(grid=5), PinHeatGetScan()],
)
agent.invoke({"messages": [{"role": "user", "content": (
    "Where does Joe's Pizza on Carmine St in New York rank for 'pizza', and who beats it?"
)}]})
```

This needs `langchain` and the package of your model provider as well, for example `pip install langchain
langchain-anthropic`.

## Keep the cost under control

- The grid size is fixed when you create the tool. `PinHeatRankScan(grid=3)` caps each call at 9 points.
- Each call is a new scan. Tell the agent in your prompt how many scans it may run.
- Give the agent only `PinHeatGetScan` if it should read scans and never start one.

## Other ways to connect

PinHeat also runs an [MCP server](https://pinheat.com/docs/api#mcp) for Claude, Cursor and other assistants, an
[n8n node](https://pinheat.com/docs/n8n) and a [Node-RED node](https://pinheat.com/docs/node-red).
