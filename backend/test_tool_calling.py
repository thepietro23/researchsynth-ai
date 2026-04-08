import os
import certifi

os.environ["SSL_CERT_FILE"] = certifi.where()

from langchain_groq import ChatGroq
from langchain_core.tools import tool
from config import GROQ_API_KEY, GROQ_MODEL

# Step 1: Define a simple tool
@tool
def add_numbers(a: int, b: int) -> int:
    """Add two numbers together."""
    return a + b

@tool
def search_topic(query: str) -> str:
    """Search for a research topic and return fake results for now."""
    return f"Found 3 papers on: {query}"

# Step 2: Give tools to the LLM
llm = ChatGroq(
    api_key=GROQ_API_KEY,
    model_name=GROQ_MODEL,
    temperature=0
)

llm_with_tools = llm.bind_tools([add_numbers, search_topic])

# Step 3: Ask LLM something that requires a tool
response = llm_with_tools.invoke("Search for papers on transformer architecture")

print("LLM decided to call:")
print(response.tool_calls)