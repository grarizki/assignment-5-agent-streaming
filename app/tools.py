import os
from agents import function_tool
from tavily import TavilyClient

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


@function_tool
def search_web(query: str) -> str:
    """Search the web for travel information, flights, hotels, or attractions."""
    results = tavily.search(query=query, max_results=5)
    return str(results)
