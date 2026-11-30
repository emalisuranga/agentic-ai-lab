import os

from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables from .env
load_dotenv()

# Create OpenAI client
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

# Send a message to the AI model
response = client.responses.create(
    model=os.getenv("OPENAI_MODEL", "gpt-6-luna"),
    input="Explain Agentic AI in simple Sinhala."
)

# Print AI response
print(response.output_text)
