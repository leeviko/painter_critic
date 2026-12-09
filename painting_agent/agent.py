import os
from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm


model = LiteLlm(
    model="openai/jwwqblcgkizlhxjjbkcp",
    api_base="https://api.lehmus-ai.oulu.fi/v1",
    api_key=os.environ["LEHMUS_API_KEY"],
)


root_agent = LlmAgent(
    model=model,
    name="weather_time_agent",
)
