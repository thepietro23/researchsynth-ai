import os
import certifi

os.environ["SSL_CERT_FILE"] = certifi.where()


from langchain_groq import ChatGroq
from config import GROQ_API_KEY, GROQ_MODEL

llm = ChatGroq(
    api_key=GROQ_API_KEY,
    model_name=GROQ_MODEL,
    temperature=0.3,
    max_tokens=100
)

response = llm.invoke("What is Retrieval Augmented Generation in 2 lines?")
print(response.content)