"""Create, invoke, and clean up a saved Foundry prompt agent. Run with --help for CI mode."""

import argparse
import os
from uuid import uuid4

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition
from azure.identity import AzureCliCredential
from dotenv import load_dotenv


def invoke(project: AIProjectClient, name: str, question: str) -> str:
    with project.get_openai_client(agent_name=name) as client:
        conversation = client.conversations.create()
        try:
            response = client.responses.create(input=question, conversation=conversation.id)
            if response.status != "completed" or not response.output_text.strip():
                raise RuntimeError(f"Response {response.id} has status {response.status} or no text")
            return response.output_text
        finally:
            client.conversations.delete(conversation.id)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--existing", metavar="AGENT", help="Invoke without creating or deleting this agent")
    parser.add_argument("--runtime", choices=("prompt", "harness"), default="prompt")
    args = parser.parse_args()
    if args.runtime == "harness" and not args.existing:
        parser.error("Deploy the managed-harness example first, then pass its name with --existing")

    load_dotenv()
    question = "What are two things to check before a new developer's first pull request?"
    with AzureCliCredential() as credential, AIProjectClient(
        endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential, allow_preview=True
    ) as project:
        if args.existing:
            definition = project.agents.get(args.existing).versions.latest.definition
            if not isinstance(definition, PromptAgentDefinition):
                raise ValueError(f"{args.existing} is not a prompt agent")
            harness = definition.harness
            if args.runtime == "prompt" and harness is not None:
                raise ValueError(f"{args.existing} does not use the default prompt runtime")
            if args.runtime == "harness" and (
                harness is None or harness.type not in ("microsoft_copilot_preview", "github_copilot_preview")
            ):
                raise ValueError(f"{args.existing} does not use the Copilot harness")
            print(invoke(project, args.existing, question))
            return

        name = f"onboarding-{uuid4().hex[:12]}"
        agent = project.agents.create_version(
            agent_name=name,
            definition=PromptAgentDefinition(
                model=os.environ["FOUNDRY_MODEL"],
                instructions="Help new developers prepare a first pull request. Give a short, practical checklist.",
            ),
        )
        try:
            print(f"Created {agent.name}, version {agent.version}")
            print(invoke(project, agent.name, question))
        finally:
            project.agents.delete(agent.name)


if __name__ == "__main__":
    main()
