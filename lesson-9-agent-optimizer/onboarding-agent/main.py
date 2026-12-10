# Copyright (c) Microsoft. All rights reserved.
"""Lesson 9: a deliberately weak Developer Onboarding agent that the agent optimizer can improve.

The agent reads its model, instructions and tool descriptions from .agent_configs/ through the
azure-ai-agentserver-optimization package. During an optimization run, the service points the same
code at a candidate configuration, so you never change code to try a candidate.

Run locally from the azd project folder:  azd ai agent run --no-client
Deploy to Microsoft Foundry:               azd deploy
"""

import os

from agent_framework import Agent
from agent_framework.foundry import FoundryChatClient
from agent_framework_foundry_hosting import ResponsesHostServer
from azure.ai.agentserver.optimization import load_config
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

from onboarding_tools import TOOLS


def create_agent(credential):
    endpoint = os.getenv("FOUNDRY_PROJECT_ENDPOINT") or os.getenv("AZURE_AI_PROJECT_ENDPOINT")
    if not endpoint:
        raise ValueError("Set FOUNDRY_PROJECT_ENDPOINT before starting the agent")

    # Candidate (during an optimization run) > local candidate folder > .agent_configs/baseline.
    config = load_config()
    if config is None:
        raise RuntimeError("No optimizer config found. Keep .agent_configs/baseline next to main.py.")

    client = FoundryChatClient(
        project_endpoint=endpoint,
        model=config.model or os.getenv("MODEL_DEPLOYMENT", "gpt-5.1"),
        credential=credential,
    )
    return Agent(
        client=client,
        name="OnboardingAgent",
        instructions=config.compose_instructions(),
        tools=config.apply_tool_descriptions(list(TOOLS)),
        default_options={"store": False},  # The hosting adapter manages Responses history.
    )


def main():
    load_dotenv()
    with DefaultAzureCredential() as credential:
        ResponsesHostServer(create_agent(credential)).run()


if __name__ == "__main__":
    main()
