# Copyright (c) Microsoft. All rights reserved.

import os
import platform
import socket

from agent_framework import Agent, tool
from agent_framework.foundry import FoundryChatClient
from agent_framework_foundry_hosting import ResponsesHostServer
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv


@tool(approval_mode="never_require")
def describe_runtime() -> dict:
    """Report facts about the process that is answering. Use this to answer where the agent runs."""
    return {
        "hostname": socket.gethostname(),
        "python": platform.python_version(),
        "kubernetes_service_env": bool(os.getenv("KUBERNETES_SERVICE_HOST")),
    }


def create_agent(credential):
    endpoint = os.getenv("FOUNDRY_PROJECT_ENDPOINT") or os.getenv("AZURE_AI_PROJECT_ENDPOINT")
    model = os.getenv("AZURE_AI_MODEL_DEPLOYMENT_NAME") or os.getenv("FOUNDRY_MODEL_NAME")
    if not endpoint or not model:
        raise ValueError(
            "Set FOUNDRY_PROJECT_ENDPOINT (or AZURE_AI_PROJECT_ENDPOINT) and "
            "AZURE_AI_MODEL_DEPLOYMENT_NAME before starting the agent"
        )
    client = FoundryChatClient(project_endpoint=endpoint, model=model, credential=credential)
    return Agent(
        client=client,
        name="AksHostedAgent",
        default_options={"store": False},  # The hosting adapter manages Responses history.
        instructions=(
            "You are a friendly platform engineer's assistant. Keep answers brief. "
            "When asked where you run, call describe_runtime and report only what it returns; "
            "don't claim a hosting platform that the tool output doesn't show."
        ),
        tools=[describe_runtime],
    )


def main():
    load_dotenv()
    with DefaultAzureCredential() as credential:
        ResponsesHostServer(create_agent(credential)).run()


if __name__ == "__main__":
    main()
