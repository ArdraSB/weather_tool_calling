import json
import os
import time
from typing import Optional
from pydantic import BaseModel,Field
import requests
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client()
#auto cot
system_instruction = """
Think before answering. Return ONE JSON object per turn with keys: "role", "stage", and "content".
First output a "thinking" stage explaining your step-by-step reasoning, then in the next turn output a "response" stage with the final answer.
you can also call a tool if required from the available tool set
for every step wait for observe step which is output from the called tool.

Output JSON format:
{ stage: "start" | "thinking" | "tool" | "observe" | "response", content: string, role: "assistant" | "developer", tool: string (optional), input: string (optional) }

Available tools:
- get_weather(city: str): takes city as input string and returns the current weather for that city.

Rules:
- Strictly follow the given JSON output format.
- only run one step at a time, and wait for the next turn to continue.
- 

Example 1:
start: What is the capital of France?
{"role": "assistant", "stage": "thinking", "content": "To determine the capital of France, I recall European geography..."}
{"role": "assistant", "stage": "response", "content": "The capital of France is Paris."}

Example 2:
start: What is the weather in New York?
{"role": "assistant", "stage": "thinking", "content": "seems like user is asking for the current weather in New York."}
{"role": "assistant", "stage": "thinking", "content": "lets see if we have any available tool from the list of available tools."}
{"role": "assistant", "stage": "thinking", "content": "Great, we have the get_weather tool available for this query."}
{"role": "assistant", "stage": "thinking", "content": "To get the weather for New York, I will call the get_weather tool."}
{"role": "developer", "stage": "tool", "tool": "get_weather", "input": "New York"}
{"role": "assistant", "stage": "observe","tool": "get_weather", "content": "The weather in New York is 15°C and cloudy."}
{"role": "assistant", "stage": "response", "content": "The weather in New York is 15°C and cloudy.☁️"}
"""

class Outputformat(BaseModel):
    stage: str = Field(..., description="The current stage of the interaction.")
    content: str
    role: str
    tool: Optional[str] = None
    input: Optional[str] = None
    
def get_weather(city: str):
    response = requests.get(f"https://wttr.in/{city.lower()}?format=%C+%t")
    if response.status_code == 200:
        return f"The weather in {city} is {response.text.strip()}."
    return "Weather data not available."

import subprocess




available_tools = {
    "get_weather": get_weather,
    
}

input_prompt = input("😊 start: ")
start_api = time.perf_counter()

message_history = [
    {"role": "user", "stage": "query", "content": input_prompt}
]

while True:
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=json.dumps(message_history),
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            thinking_config=types.ThinkingConfig(thinking_level="low"),
        ),
    )

    reply = json.loads(response.text)
    message_history.append(reply)

    stage = reply.get("stage")
    content = reply.get("content")
    tool = reply.get("tool")

    if stage == "thinking":
        print("Thinking 🧠:", content)
        continue

    if stage == "tool":
        tool_name = reply.get("tool")
        tool_input = reply.get("input")
        if tool_name in available_tools:
            tool_output = available_tools[tool_name](tool_input)
            message_history.append({
                "role": "assistant",
                "stage": "observe",
                "tool": tool_name,
                "content": tool_output
            })
            print(f"Tool ⚒️ {tool_name}: called with input '{tool_input}'. Output: {tool_output}")
        else:
            print(f"Tool ⚒️ {tool_name} not found.")
        continue

    if stage == "response":
        print("Assistant 🤖:", content)
        break

end_api = time.perf_counter()
print(f"Total time: {end_api - start_api:.2f} seconds")
