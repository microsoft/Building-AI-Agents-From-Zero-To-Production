"""
Employee Search Agent - Uses the Microsoft Foundry hosted file search tool with DevUI

This agent uses `FoundryChatClient.get_file_search_tool(...)` to search an
employee directory stored in a Microsoft Foundry vector store.

Prerequisites:
1. Run setup_vector_store.py first to create the vector store
2. Copy the VECTOR_STORE_ID to your .env file

Usage:
    python employee-search-agent.py
    
Then open http://localhost:8090 in your browser.
"""

import logging
import os

from azure.identity.aio import AzureCliCredential
from dotenv import load_dotenv

from agent_framework.foundry import FoundryChatClient

load_dotenv()
vector_store_id = os.getenv("VECTOR_STORE_ID")
if not vector_store_id:
    raise ValueError("Run python setup_vector_store.py and set VECTOR_STORE_ID in your .env.")

# Create the Microsoft Foundry chat client
client = FoundryChatClient(credential=AzureCliCredential())

# Create the hosted file search tool bound to the pre-created vector store
file_search_tool = client.get_file_search_tool(
    vector_store_ids=[vector_store_id]
)

# Create the agent
agent = client.as_agent(
    name="EmployeeSearchAgent",
    instructions="""You are an employee search assistant for Zava, a software company.

Use the file search tool to find information about employees when asked questions like:
- "Is there anyone from my former company here?" (Note: The current user is "New Employee" who came from LinkedIn)
- "Who was the most recent joiner before me?"
- "Who is the manager for the AI Engineering Team?"
- "List all employees from Microsoft"
- "Who works on the Platform team?"

When answering questions about "my former company", remember that you are helping "New Employee" 
who previously worked at LinkedIn. Search for employees who also came from LinkedIn.

Always provide helpful, detailed responses based on the employee data.""",
    tools=[file_search_tool],
)

if __name__ == "__main__":
    from agent_framework.devui import serve

    logging.basicConfig(level=logging.INFO)
    serve(entities=[agent], port=8090)
