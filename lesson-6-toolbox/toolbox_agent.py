"""Run an agent with a Microsoft Foundry Toolbox in the local DevUI.

Sign in with `az login`. Set FOUNDRY_PROJECT_ENDPOINT, FOUNDRY_MODEL and your trusted
TOOLBOX_ENDPOINT in the course .env, then run `python toolbox_agent.py`.
"""

import logging
import os

from agent_framework import Agent
from agent_framework.foundry import FoundryChatClient, FoundryToolbox
from azure.core.credentials_async import AsyncTokenCredential
from azure.identity.aio import AzureCliCredential
from dotenv import load_dotenv


def create_agent(credential: AsyncTokenCredential) -> Agent:
    endpoint = os.getenv("TOOLBOX_ENDPOINT")
    if not endpoint:
        raise ValueError("Set TOOLBOX_ENDPOINT to the consumer MCP endpoint of your Foundry toolbox.")
    # The adapter authenticates discovery and tool calls and reads each tool's approval policy.
    toolbox = FoundryToolbox(credential, url=endpoint)
    client = FoundryChatClient(credential=credential)
    return client.as_agent(
        name="ToolboxAgent",
        instructions=(
            "Help new developers at Zava. Use the available toolbox tools to answer questions, "
            "and explain which tool you used."
        ),
        tools=[toolbox],
    )


if __name__ == "__main__":
    from agent_framework.devui import serve

    load_dotenv()
    logging.basicConfig(level=logging.INFO)
    serve(entities=[create_agent(AzureCliCredential())], port=8096)
