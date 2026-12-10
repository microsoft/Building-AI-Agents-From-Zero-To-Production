"""Create, version, attach and delete a Foundry skill (preview) with the SDK.

A skill is a folder with a SKILL.md file. Skill versions are immutable: every upload makes a
new version, and the skill's default_version says which one agents get when they do not pin one.

Run from this folder, after `az login` and with FOUNDRY_PROJECT_ENDPOINT set:

    python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
    python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
    python manage_skill.py list
    python manage_skill.py attach dev-onboarding 1 --agent-name my-skill-agent
    python manage_skill.py ask my-skill-agent "What should I do in my first week?"
    python manage_skill.py delete dev-onboarding

`attach` needs FOUNDRY_MODEL (a reasoning model that supports tool calling) and a project in a
region that supports the Microsoft Copilot harness (preview). `delete` removes the skill and
all of its versions.
"""

from __future__ import annotations

import argparse
import io
import os
import re
import sys
import zipfile
from pathlib import Path

SKILL_NAME_PATTERN = re.compile(r"^[a-z0-9]([a-z0-9\-]*[a-z0-9])?$")
FRONT_MATTER = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n?(.*)\Z", re.S)
MAX_NAME_LENGTH = 64
MAX_DESCRIPTION_LENGTH = 1024


def parse_skill_md(text: str) -> dict[str, str]:
    """Return name, description and body from a SKILL.md, or raise ValueError.

    Foundry needs unquoted name and description values in the front matter.
    """
    match = FRONT_MATTER.match(text)
    if not match:
        raise ValueError("SKILL.md must start with a front matter block between --- lines")
    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        key, separator, value = line.partition(":")
        if separator:
            fields[key.strip()] = value.strip()
    for required in ("name", "description"):
        if not fields.get(required):
            raise ValueError(f"front matter is missing '{required}'")
        if fields[required][0] in "\"'":
            raise ValueError(f"'{required}' must be unquoted in the front matter")
    validate_skill_name(fields["name"])
    if len(fields["description"]) > MAX_DESCRIPTION_LENGTH:
        raise ValueError(f"description is longer than {MAX_DESCRIPTION_LENGTH} characters")
    body = match.group(2).strip()
    if not body:
        raise ValueError("SKILL.md needs instructions after the front matter")
    return {"name": fields["name"], "description": fields["description"], "body": body}


def validate_skill_name(name: str) -> str:
    if len(name) > MAX_NAME_LENGTH or not SKILL_NAME_PATTERN.match(name):
        raise ValueError(
            "skill names use lowercase letters, digits and hyphens, "
            f"cannot start or end with a hyphen, and have at most {MAX_NAME_LENGTH} characters"
        )
    if "--" in name:
        raise ValueError("avoid consecutive hyphens in a skill name")
    return name


def package_skill(folder: Path, skill_name: str) -> bytes:
    """Zip a skill folder with SKILL.md at the archive root; check it matches skill_name."""
    skill_md = folder / "SKILL.md"
    if not skill_md.is_file():
        raise ValueError(f"{folder} has no SKILL.md at its root")
    meta = parse_skill_md(skill_md.read_text(encoding="utf-8"))
    if meta["name"] != skill_name:
        raise ValueError(f"front matter name '{meta['name']}' must equal the skill name '{skill_name}'")
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(folder).as_posix())
    return buffer.getvalue()


def get_endpoint() -> str:
    endpoint = os.environ.get("FOUNDRY_PROJECT_ENDPOINT")
    if not endpoint:
        raise SystemExit("Set FOUNDRY_PROJECT_ENDPOINT to your Foundry project endpoint.")
    return endpoint


def upload(project, name: str, folder: Path):
    """Upload a folder as a new skill version and make it the default version."""
    from azure.ai.projects.models import CreateSkillVersionFromFilesBody

    archive = package_skill(folder, name)
    created = project.beta.skills.create_from_files(
        name, content=CreateSkillVersionFromFilesBody(files=[(f"{name}.zip", archive)])
    )
    skill = project.beta.skills.get(name=name)
    if skill.default_version != created.version:
        skill = project.beta.skills.update(name, default_version=created.version)
    print(f"{name}: uploaded version {created.version}, default version {skill.default_version}")
    return created


def attach_skill(project, agent_name: str, skill_name: str, version: str):
    """Create a prompt agent on the Microsoft Copilot harness that pins one skill version."""
    from azure.ai.projects.models import MicrosoftCopilotHarness, PromptAgentDefinition, SkillReference

    model = os.environ.get("FOUNDRY_MODEL")
    if not model:
        raise SystemExit("Set FOUNDRY_MODEL to a reasoning model deployment name.")
    agent = project.agents.create_version(
        agent_name=agent_name,
        definition=PromptAgentDefinition(
            model=model,
            instructions="You are a helpful assistant for new developers.",
            harness=MicrosoftCopilotHarness(),
            skills=[SkillReference(name=skill_name, version=version)],
        ),
    )
    print(f"Created agent {agent.name} version {agent.version} with {skill_name} v{version}")
    return agent


def ask_agent(project, agent_name: str, question: str) -> str:
    # Copilot harness agents are only reachable through their own agent endpoint route.
    openai_client = project.get_openai_client(agent_name=agent_name)
    # The harness needs a conversation on every call.
    conversation = openai_client.conversations.create()
    response = openai_client.responses.create(input=question, conversation=conversation.id)
    return response.output_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("create", "version"):
        sub = commands.add_parser(command, help="upload a folder as a skill version")
        sub.add_argument("name")
        sub.add_argument("folder", type=Path)
    commands.add_parser("list", help="list skills and their default versions")
    versions = commands.add_parser("versions", help="list the versions of one skill")
    versions.add_argument("name")
    default = commands.add_parser("default", help="make an existing version the default")
    default.add_argument("name")
    default.add_argument("version")
    attach = commands.add_parser("attach", help="attach a pinned skill version to a prompt agent")
    attach.add_argument("name")
    attach.add_argument("version")
    attach.add_argument("--agent-name", required=True)
    ask = commands.add_parser("ask", help="send one question to an agent")
    ask.add_argument("agent_name")
    ask.add_argument("question")
    delete = commands.add_parser("delete", help="delete a skill and all its versions")
    delete.add_argument("name")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    from azure.ai.projects import AIProjectClient
    from azure.identity import AzureCliCredential

    with (
        AzureCliCredential(process_timeout=600) as credential,
        AIProjectClient(endpoint=get_endpoint(), credential=credential, allow_preview=True) as project,
    ):
        if args.command in ("create", "version"):
            upload(project, args.name, args.folder)
        elif args.command == "list":
            for skill in project.beta.skills.list():
                print(f"{skill.name}  default={skill.default_version}  latest={skill.latest_version}")
        elif args.command == "versions":
            for item in project.beta.skills.list_versions(args.name):
                print(f"{item.name}  version={item.version}")
        elif args.command == "default":
            skill = project.beta.skills.update(args.name, default_version=args.version)
            print(f"{skill.name}: default version is now {skill.default_version}")
        elif args.command == "attach":
            attach_skill(project, args.agent_name, args.name, args.version)
        elif args.command == "ask":
            print(ask_agent(project, args.agent_name, args.question))
        elif args.command == "delete":
            project.beta.skills.delete(name=args.name)
            print(f"Deleted skill {args.name} and all of its versions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
