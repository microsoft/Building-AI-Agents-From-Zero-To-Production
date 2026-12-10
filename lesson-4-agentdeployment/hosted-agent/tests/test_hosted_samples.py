"""Run from hosted-agent: python -m unittest discover -s tests -v."""

import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import httpx
from agent_framework_foundry_hosting import ResponsesHostServer
from azure.identity import DefaultAzureCredential

from deploy import container_definition
from main import create_agent


class HostedAgentTests(unittest.IsolatedAsyncioTestCase):
    async def test_registered_container_can_start_and_pass_readiness(self):
        # Feed the SDK's serialized version configuration back into the real runtime
        # as Foundry would. No token or model is needed for the platform probe.
        image = "registry.invalid/onboarding:test"
        definition = container_definition(image, "vs_fixture", "my-deployment").as_dict()
        self.assertEqual(definition["container_configuration"]["image"], image)
        self.assertEqual(definition["protocol_versions"], [{"protocol": "responses", "version": "2.0.0"}])
        state = self.enterContext(TemporaryDirectory(dir=Path.cwd()))
        env = {
            **definition["environment_variables"], "AGENTSERVER_STATE_ROOT": state,
            "FOUNDRY_PROJECT_ENDPOINT": "https://foundry.invalid/api/projects/test",
        }
        with patch.dict(os.environ, env, clear=True), DefaultAzureCredential() as credential:
            agent = create_agent(credential)
            self.assertEqual(agent.client.model, "my-deployment")
            tools = {tool["type"]: tool for tool in agent.default_options["tools"]}
            self.assertEqual(tools["file_search"]["vector_store_ids"], ["vs_fixture"])
            self.assertEqual(tools["mcp"]["server_label"], "microsoft_learn")
            host = ResponsesHostServer(agent)
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=host), base_url="http://test") as client:
                self.assertEqual((await client.get("/readiness")).status_code, 200)
            await agent.client.close()

    def test_missing_vector_store_fails_before_creating_client(self):
        with patch.dict(os.environ, {"AZURE_AI_PROJECT_ENDPOINT": "https://foundry.invalid"}, clear=True):
            with self.assertRaisesRegex(ValueError, "VECTOR_STORE_ID"):
                create_agent(None)
