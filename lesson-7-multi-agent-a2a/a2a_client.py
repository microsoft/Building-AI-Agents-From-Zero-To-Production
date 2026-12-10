"""
A2A Client - Call a remote agent over the Agent-to-Agent (A2A) protocol

This connects to an agent exposed as an A2A service (for example the companion
`a2a_server.py`), discovers its Agent Card from the URL, and calls it exactly like a local
Microsoft Agent Framework agent. The transport, discovery, and task handling are handled by
the A2A protocol - your code just calls `agent.run(...)`.

This is the "consume" half of A2A: an orchestrator can hold references to many remote
`A2AAgent`s - each owned by a different team or organisation - and route work to them as
networked peers instead of hardcoding them into one process.

Prerequisites:
1. The A2A server is running: `python a2a_server.py` (in another terminal).

Usage:
    python a2a_client.py "Write a Python function that reverses a string."
"""

import asyncio
import os
import sys

import httpx
from a2a.client import A2ACardResolver
from dotenv import load_dotenv

from agent_framework.a2a import A2AAgent


async def ask_agent(url: str, query: str) -> str:
    async with httpx.AsyncClient(timeout=60) as http:
        card = await A2ACardResolver(http, url).get_agent_card()
        async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
            result = await remote_agent.run(query)
            return result.text


if __name__ == "__main__":
    load_dotenv()
    url = os.getenv("A2A_SERVER_URL", "http://localhost:9000")
    query = " ".join(sys.argv[1:]) or "Write a Python function that reverses a string."
    print(f"Calling remote agent at {url} ...\n")
    print(asyncio.run(ask_agent(url, query)))
