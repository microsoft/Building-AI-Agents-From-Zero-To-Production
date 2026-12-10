"""Register an onboarding container with Foundry. Use --help for the available actions."""

import argparse
import os
from pathlib import Path
import subprocess

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import (
    AgentEndpointProtocol,
    ContainerConfiguration,
    HostedAgentDefinition,
    ProtocolVersionRecord,
)
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent


def container_definition(image: str, vector_store: str, model: str) -> HostedAgentDefinition:
    return HostedAgentDefinition(
        cpu="1",
        memory="2Gi",
        protocol_versions=[ProtocolVersionRecord(protocol=AgentEndpointProtocol.RESPONSES, version="2.0.0")],
        container_configuration=ContainerConfiguration(image=image),
        environment_variables={"MODEL_DEPLOYMENT": model, "VECTOR_STORE_ID": vector_store, "PYTHONNOUSERSITE": "1"},
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--build", action="store_true", help="Build and push IMAGE_URI, then register a version")
    action.add_argument("--deploy", action="store_true", help="Register a version using an image already pushed")
    action.add_argument("--status", metavar="VERSION", help="Check readiness of the specified version")
    action.add_argument("--test", action="store_true", help="Send a billable test prompt to the agent endpoint")
    args = parser.parse_args()
    load_dotenv(HERE.parent / ".env")
    endpoint = os.getenv("AZURE_AI_PROJECT_ENDPOINT")
    if not endpoint:
        parser.error("Set AZURE_AI_PROJECT_ENDPOINT in the environment or lesson .env")
    name = os.getenv("HOSTED_AGENT_NAME", "dev-onboarding")

    with DefaultAzureCredential() as credential, AIProjectClient(
        endpoint=endpoint, credential=credential, allow_preview=True
    ) as project:
        if args.build or args.deploy:
            image = os.getenv("IMAGE_URI")
            vector_store = os.getenv("VECTOR_STORE_ID")
            if not image or not vector_store:
                parser.error("Set IMAGE_URI and VECTOR_STORE_ID before building or deploying")
            if args.build:
                subprocess.run(["docker", "build", "--platform", "linux/amd64", "-t", image, "."], cwd=HERE, check=True)
                subprocess.run(["docker", "push", image], check=True)
            version = project.agents.create_version(
                agent_name=name,
                definition=container_definition(image, vector_store, os.getenv("MODEL_DEPLOYMENT", "gpt-5.1")),
            )
            print(f"Registered {version.name} version {version.version}. Check readiness with --status {version.version}.")
        elif args.status:
            version = project.agents.get_version(agent_name=name, agent_version=args.status)
            print(f"{version.name} version {version.version}: {version.status}")
            if version.status == "failed":
                raise SystemExit("Provisioning failed; check this agent version's logs in the Foundry portal.")
        else:
            with project.get_openai_client(agent_name=name) as client:
                response = client.responses.create(input="Hello! How can you help with developer onboarding?")
                if not response.output_text:
                    raise SystemExit("Agent returned no text")
                print(response.output_text)


if __name__ == "__main__":
    main()
