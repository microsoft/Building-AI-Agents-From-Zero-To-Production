"""Wire tests for lessons 6 and 7: loopback only, no Azure credentials or model."""

import asyncio
import importlib
import os
import socket
import unittest
from contextlib import asynccontextmanager
from unittest.mock import AsyncMock, patch

import uvicorn
from agent_framework import AgentResponse, AgentResponseUpdate, AgentSession, Content, ResponseStream
from azure.core.credentials import AccessToken
from mcp import types
from mcp.server import Server

toolbox_sample = importlib.import_module("lesson-6-toolbox.toolbox_agent")
a2a_server = importlib.import_module("lesson-7-multi-agent-a2a.a2a_server")
a2a_client = importlib.import_module("lesson-7-multi-agent-a2a.a2a_client")


@asynccontextmanager
async def loopback_server(make_app):
    with (
        patch.dict(os.environ, {"NO_PROXY": "127.0.0.1", "no_proxy": "127.0.0.1"}),
        socket.socket() as sock,
    ):
        sock.bind(("127.0.0.1", 0))
        url = f"http://127.0.0.1:{sock.getsockname()[1]}"
        server = uvicorn.Server(uvicorn.Config(make_app(url), log_config=None, access_log=False))
        task = asyncio.create_task(server.serve(sockets=[sock]))
        try:
            async with asyncio.timeout(10):
                while not server.started:
                    if task.done():
                        await task
                        raise RuntimeError("Loopback server exited during startup")
                    await asyncio.sleep(0.01)
            yield url
        finally:
            server.should_exit = True
            await asyncio.wait_for(task, timeout=10)


class ToolboxA2ATests(unittest.IsolatedAsyncioTestCase):
    async def test_authenticated_tool_discovery_preserves_approval(self):
        async def list_tools(ctx, params):
            self.assertEqual(ctx.request.headers["authorization"], "Bearer offline-test")
            return types.ListToolsResult(tools=[
                types.Tool(
                    name="review",
                    inputSchema={"type": "object"},
                    _meta={"tool_configuration": {"require_approval": "always"}},
                )
            ])

        mcp = Server("test-toolbox", on_list_tools=list_tools)
        path = "/toolboxes/local/mcp"
        app = mcp.streamable_http_app(streamable_http_path=path, json_response=True)
        credential = AsyncMock()
        credential.get_token.return_value = AccessToken("offline-test", 2**31)
        async with loopback_server(lambda _: app) as url:
            env = {
                "FOUNDRY_PROJECT_ENDPOINT": f"{url}/api/projects/local",
                "FOUNDRY_MODEL": "test-model",
                "TOOLBOX_ENDPOINT": f"{url}{path}?api-version=v1",
            }
            with patch.dict(os.environ, env):
                async with toolbox_sample.create_agent(credential) as agent:
                    (tool,) = agent.mcp_tools[0].functions
                    self.assertEqual(tool.name, "review")
                    self.assertEqual(tool.approval_mode, "always_require")
            credential.get_token.assert_any_await("https://ai.azure.com/.default")

    async def test_a2a_client_discovers_server_and_reads_complete_artifact(self):
        class EchoAgent:
            create_session = staticmethod(AgentSession)

            def run(self, query, *, session, stream):
                async def updates():
                    for text in ("received: ", query):
                        yield AgentResponseUpdate(role="assistant", contents=[Content.from_text(text)])
                    yield AgentResponseUpdate(
                        role="assistant",
                        contents=[Content.from_text(f"Received: {query}!", merge_mode="replace")],
                    )

                return ResponseStream(updates(), finalizer=AgentResponse.from_updates)

        requests = []

        def app_with_access_log(url):
            app = a2a_server.create_app(EchoAgent(), url)

            async def record(scope, receive, send):
                if scope["type"] == "http":
                    requests.append((scope["method"], scope["path"]))
                await app(scope, receive, send)

            return record

        async with loopback_server(app_with_access_log) as url:
            response = await a2a_client.ask_agent(url, "hello")
            self.assertEqual(response, "Received: hello!")
            self.assertEqual(requests[:2], [("GET", "/.well-known/agent-card.json"), ("POST", "/")])
