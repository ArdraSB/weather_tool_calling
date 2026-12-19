# Weather Tool-Calling Demo

A small Python example of model-driven tool calling with the Google Gemini API. The assistant can answer general prompts and call a `get_weather` tool to retrieve current conditions for a city from [wttr.in](https://wttr.in/).

## How it works

`tool_call.py` sends the conversation to Gemini and expects a JSON response with an interaction stage. When Gemini requests the `get_weather` tool, the script runs it, adds the result to the conversation, and sends that observation back to Gemini. The assistant's final response is printed to the terminal.

`api_call.py` is a standalone example that calls the same weather endpoint for Delhi.

## Requirements

Python 3.9 or newer and the following project dependencies (selected from `requirements.txt`):

- `google-genai==3.10.0` - Gemini API client
- `pydantic==2.14.3` - response model
- `python-dotenv==1.2.4` - loads the API key from `.env`
- `requests==2.34.2` - requests weather data from wttr.in

Install only these dependencies:

```bash
python -m pip install google-genai==3.10.0 pydantic==2.14.3 python-dotenv==1.2.4 requests==2.34.2
```

## Configure

Create a `.env` file in the project directory and add your Google Gemini API key:

```dotenv
GEMINI_API_KEY=your_gemini_api_key
```

The Google GenAI client reads `GEMINI_API_KEY` from the environment. Keep the key private and do not commit `.env`.

## Run

From the project directory:

```bash
python tool_call.py
```

Enter a prompt when asked, for example:

```text
What is the weather in Delhi?
```

To run the standalone weather API example:

```bash
python api_call.py
```
