"""Create or delete the tiny prompt agent that the Lesson 10 routines invoke.

Run from this folder (needs `az login` and FOUNDRY_PROJECT_ENDPOINT + FOUNDRY_MODEL):

    python standup_agent.py create --name standup-digest
    python standup_agent.py ask --name standup-digest   # optional smoke test
    python standup_agent.py delete --name standup-digest
"""

import argparse
import os
import sys

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition
from azure.identity import AzureCliCredential

INSTRUCTIONS = (
    "You write a daily standup digest for a small software team. "
    "Given a short note about the day, reply with exactly three bullets: "
    "Yesterday, Today, Blockers. Keep it under 80 words. "
    "If the note is empty, say what you would need to write the digest."
)


def build_definition(model: str) -> PromptAgentDefinition:
    """A prompt agent is instructions plus a model: no tools, no code to host."""
    return PromptAgentDefinition(model=model, instructions=INSTRUCTIONS)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=("create", "ask", "delete"))
    parser.add_argument("--name", default=os.environ.get("AGENT_NAME", "standup-digest"))
    args = parser.parse_args(argv)

    with AzureCliCredential(process_timeout=600) as credential, AIProjectClient(
        endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential, allow_preview=True
    ) as project:
        if args.action == "create":
            agent = project.agents.create_version(
                agent_name=args.name, definition=build_definition(os.environ["FOUNDRY_MODEL"])
            )
            print(f"Created agent {agent.name}, version {agent.version}")
        elif args.action == "ask":
            with project.get_openai_client(agent_name=args.name) as client:
                response = client.responses.create(input="Shipped the login fix. Reviewing two pull requests today.")
                print(response.output_text)
        else:
            # force=True also removes the agent when it still has sessions.
            project.agents.delete(args.name, force=True)
            print(f"Deleted agent {args.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
