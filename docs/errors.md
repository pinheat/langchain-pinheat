# Errors

A tool call that fails doesn't raise in an agent run: the message goes back to the model as the tool's answer
(`handle_tool_error` is on). Create the tool with `handle_tool_error=False` to get a `ToolException` instead.

| Message | What to do |
| --- | --- |
| `Set PINHEAT_API_KEY. ...` | Set the environment variable or pass `api_key` |
| `That API key is not valid.` | The key was revoked or copied wrong. Create a new one under [API keys](https://pinheat.com/dashboard/api) |
| `No such business on Google Maps. ...` | Check the name, city and country |
| `This scan needs 25 points. Top up to run it.` | Use a smaller grid or [add points](https://pinheat.com/pricing) |
| `Couldn't reach PinHeat: ...` | Network problem. If a scan had started, read it by its id before you run it again |

Found a bug? [Open an issue](https://github.com/pinheat/langchain-pinheat/issues). For your account, write to
support@pinheat.com.
