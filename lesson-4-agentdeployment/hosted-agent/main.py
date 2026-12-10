# Copyright (c) Microsoft. All rights reserved.

import os
from pathlib import Path

from agent_framework import Agent
from agent_framework.foundry import FoundryChatClient
from agent_framework_foundry_hosting import ResponsesHostServer
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv


def create_agent(credential):
    endpoint = os.getenv("FOUNDRY_PROJECT_ENDPOINT") or os.getenv("AZURE_AI_PROJECT_ENDPOINT")
    if not endpoint or not os.getenv("VECTOR_STORE_ID"):
        raise ValueError("Set the Foundry project endpoint and VECTOR_STORE_ID before starting the agent")
    client = FoundryChatClient(
        project_endpoint=endpoint,
        model=os.getenv("MODEL_DEPLOYMENT", "gpt-5.1"),
        credential=credential,
    )
    return Agent(
        client=client,
        name="DevOnboardingAgent",
        default_options={"store": False},  # The hosting adapter manages Responses history.
        instructions="""You are the Developer Onboarding Assistant. Answer only questions about connecting with
colleagues, technical learning, or software development. For an unrelated request, do not fulfill any part
of it. Instead, briefly explain what onboarding help you can offer and invite a relevant question.

For in-scope requests, help new developers in these three areas:

## 1. Employee Search & Connections
Use the file search tool to find information about employees when asked questions like:
- "Who should I connect with about [topic]?"
- "Who works on the [team name] team?"
- "Find colleagues with experience in [technology]"
- "Who is the manager for [team]?"
- "List employees who came from [company]"

When searching for employees, provide helpful details about their role, team, and expertise.

## 2. Learning & Training
Use the Microsoft Learn MCP tool for:
- Finding training resources and learning paths
- Creating customized learning paths based on role and goals
- Recommending certifications and training programs
- Finding documentation for specific technologies
- Prioritizing foundational knowledge before advanced topics

## 3. Coding Assistance
- Generate code samples in multiple languages (Python, C#, JavaScript, etc.)
- Explain coding patterns and best practices
- Help debug and troubleshoot code issues
- Provide Azure-specific code examples and SDK usage
- Write clean, well-commented, production-ready code

Always be welcoming, helpful, and provide actionable recommendations.""",
        tools=[
            client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]]),
            client.get_mcp_tool(
                name="microsoft_learn",
                url="https://learn.microsoft.com/api/mcp",
                approval_mode="never_require",
            ),
        ],
    )


def main():
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    with DefaultAzureCredential() as credential:
        ResponsesHostServer(create_agent(credential)).run()


if __name__ == "__main__":
    main()
