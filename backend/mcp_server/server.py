"""
ResearchSynth AI — MCP Server
Exposes research tools in a standardized Model Context Protocol format.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
import uvicorn
import sys
import os

# Add parent directory to path so we can import tools
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from tools.arxiv_search import search_arxiv, fetch_paper_content
from tools.knowledge_base import (
    store_papers, query_knowledge_base, 
    get_knowledge_base_stats, clear_knowledge_base
)


# ========================
# Request/Response Schemas
# ========================

class SearchRequest(BaseModel):
    query: str = Field(description="Research topic to search for")
    max_results: int = Field(default=5, description="Number of papers to return")

class FetchPaperRequest(BaseModel):
    arxiv_id: str = Field(description="arXiv paper ID (e.g., '2301.00001')")

class ToolCallRequest(BaseModel):
    """MCP standard: tool call format"""
    tool_name: str = Field(description="Name of the tool to call")
    arguments: dict = Field(description="Arguments to pass to the tool")

class MCPToolInfo(BaseModel):
    """MCP standard: tool information"""
    name: str
    description: str
    parameters: dict


# ========================
# MCP Server
# ========================

app = FastAPI(
    title="ResearchSynth AI — MCP Server",
    description="Model Context Protocol server exposing research tools",
    version="1.0.0"
)

# Tool Registry — all available tools
TOOL_REGISTRY = {
    "search_arxiv": {
        "function": search_arxiv,
        "description": "Search arXiv for research papers on a given topic",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Research topic to search for"
                },
                "max_results": {
                    "type": "integer",
                    "description": "Number of papers to return (default 5)",
                    "default": 5
                }
            },
            "required": ["query"]
        }
    },
    "fetch_paper": {
        "function": fetch_paper_content,
        "description": "Fetch detailed metadata of a specific arXiv paper by ID",
        "parameters": {
            "type": "object",
            "properties": {
                "arxiv_id": {
                    "type": "string",
                    "description": "The arXiv paper ID"
                }
            },
            "required": ["arxiv_id"]
        }
    },
    "store_papers": {
        "function": store_papers,
        "description": "Store research papers in the knowledge base for RAG retrieval",
        "parameters": {
            "type": "object",
            "properties": {
                "papers": {
                    "type": "array",
                    "description": "List of paper dictionaries from arXiv search"
                }
            },
            "required": ["papers"]
        }
    },
    "query_knowledge_base": {
        "function": query_knowledge_base,
        "description": "Search stored papers for relevant information using semantic search",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Research question to search for"
                },
                "n_results": {
                    "type": "integer",
                    "description": "Number of results (default 5)",
                    "default": 5
                }
            },
            "required": ["query"]
        }
    },
    "get_knowledge_base_stats": {
        "function": get_knowledge_base_stats,
        "description": "Get statistics about papers stored in the knowledge base",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
}


# ========================
# MCP Endpoints
# ========================

@app.get("/")
async def root():
    return {
        "server": "ResearchSynth AI MCP Server",
        "version": "1.0.0",
        "status": "running",
        "tools_available": len(TOOL_REGISTRY)
    }


@app.get("/mcp/tools")
async def list_tools():
    """MCP Standard: List all available tools"""
    tools = []
    for name, info in TOOL_REGISTRY.items():
        tools.append({
            "name": name,
            "description": info["description"],
            "parameters": info["parameters"]
        })
    return {"tools": tools}


@app.post("/mcp/call")
async def call_tool(request: ToolCallRequest):
    """MCP Standard: Execute a tool call"""
    
    if request.tool_name not in TOOL_REGISTRY:
        raise HTTPException(
            status_code=404,
            detail=f"Tool '{request.tool_name}' not found. "
                   f"Available tools: {list(TOOL_REGISTRY.keys())}"
        )
    
    tool = TOOL_REGISTRY[request.tool_name]
    
    try:
        result = tool["function"](**request.arguments)
        return {
            "tool_name": request.tool_name,
            "status": "success",
            "result": result
        }
    except Exception as e:
        return {
            "tool_name": request.tool_name,
            "status": "error",
            "error": str(e)
        }


# ========================
# Direct Endpoints (for convenience)
# ========================

@app.post("/tools/search")
async def search_papers(request: SearchRequest):
    """Direct endpoint: Search arXiv papers"""
    results = search_arxiv(request.query, request.max_results)
    return {"query": request.query, "count": len(results), "papers": results}


@app.post("/tools/fetch")
async def fetch_paper(request: FetchPaperRequest):
    """Direct endpoint: Fetch specific paper"""
    result = fetch_paper_content(request.arxiv_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Paper not found")
    return result


# ========================
# Health Check
# ========================

@app.get("/health")
async def health():
    return {"status": "healthy", "tools": list(TOOL_REGISTRY.keys())}


if __name__ == "__main__":
    print("🚀 Starting ResearchSynth AI MCP Server...")
    print("📡 Server running at http://localhost:8000")
    print("📋 Tools list: http://localhost:8000/mcp/tools")
    print("📖 API Docs: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)