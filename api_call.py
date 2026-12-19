import requests

def get_weather(city: str):
    response = requests.get(f"https://wttr.in/{city.lower()}?format=%C+%t")
    if response.status_code == 200:
        return f"The weather in {city} is {response.text.strip()}."
    return "Weather data not available."


print(get_weather("Delhi"))  # Example usage
