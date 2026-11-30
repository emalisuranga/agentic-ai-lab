import os

# Tests must never call the real OpenAI API. Set a dummy key before the app is
# imported so AsyncOpenAI() can be created without a .env file (e.g. in CI).
# load_dotenv() does not override variables that are already set.
os.environ["OPENAI_API_KEY"] = "test-key"
