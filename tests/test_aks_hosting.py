"""Offline tests for lesson 8 (hosted agents on your own AKS cluster, preview).

No Azure credentials, cluster or model are needed.
"""

import contextlib
import copy
import importlib
import io
import json
import os
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import httpx
from agent_framework_foundry_hosting import ResponsesHostServer
from azure.identity import DefaultAzureCredential

LESSON = Path(__file__).resolve().parents[1] / "lesson-8-hosted-agents-on-aks"
preflight = importlib.import_module("lesson-8-hosted-agents-on-aks.aks_preflight")
aks_agent = importlib.import_module("lesson-8-hosted-agents-on-aks.agent.main")

SUBSCRIPTION = "00000000-0000-0000-0000-000000000000"
GOOD_IMAGE = "AKSAzureLinux-V3katagen2-202608.14.0"


def compliant_cluster():
    """A cluster that meets every documented requirement."""
    return {
        "name": "aks-fixture",
        "id": f"/subscriptions/{SUBSCRIPTION}/resourceGroups/rg/providers/Microsoft.ContainerService/managedClusters/aks-fixture",
        "location": "westus2",
        "kubernetesVersion": "1.36.3",
        "provisioningState": "Succeeded",
        "sku": {"name": "Base", "tier": "Standard"},
        "identity": {"type": "SystemAssigned"},
        "servicePrincipalProfile": {"clientId": "msi"},
        "oidcIssuerProfile": {"enabled": True},
        "securityProfile": {"workloadIdentity": {"enabled": True}},
        "networkProfile": {
            "networkPlugin": "azure",
            "networkPluginMode": "overlay",
            "networkPolicy": "cilium",
        },
        "agentPoolProfiles": [
            {"name": "system", "mode": "System", "osType": "Linux", "count": 1, "provisioningState": "Succeeded"},
            {
                "name": "sandbox",
                "mode": "User",
                "osType": "Linux",
                "osSku": "AzureLinux",
                "workloadRuntime": "KataVmIsolation",
                "nodeLabels": {"agents.ai.azure.com/sandbox-node": "true"},
                "nodeImageVersion": GOOD_IMAGE,
                "count": 1,
                "provisioningState": "Succeeded",
            },
        ],
    }


def failed_checks(cluster, location=None):
    return {f.check for f in preflight.evaluate(cluster, location) if f.status == "fail"}


def sandbox(cluster):
    return cluster["agentPoolProfiles"][1]


class PreflightTests(unittest.TestCase):
    def test_compliant_cluster_passes(self):
        findings = preflight.evaluate(compliant_cluster(), "westus2")
        self.assertEqual([f for f in findings if f.status != "pass"], [])

    def test_each_documented_requirement_is_enforced(self):
        def mutate(change):
            cluster = compliant_cluster()
            change(cluster)
            return cluster

        cases = {
            "Kubernetes version": lambda c: c.update(kubernetesVersion="1.30.9"),
            "AKS Standard": lambda c: c.update(sku={"name": "Automatic", "tier": "Standard"}),
            "Network plugin": lambda c: c["networkProfile"].update(networkPlugin="kubenet", networkPluginMode=None),
            "Network policy": lambda c: c["networkProfile"].update(networkPolicy=None),
            "Cluster identity": lambda c: c.update(servicePrincipalProfile={"clientId": "1111"}, identity=None),
            "OIDC issuer": lambda c: c.update(oidcIssuerProfile={"enabled": False}),
            "Workload Identity": lambda c: c.update(securityProfile={"workloadIdentity": {"enabled": False}}),
            "Cluster provisioning": lambda c: c.update(provisioningState="Updating"),
            "Dedicated agent pool": lambda c: sandbox(c).update(nodeLabels={}),
            "Agent pool 'sandbox': mode": lambda c: sandbox(c).update(mode="System"),
            "Agent pool 'sandbox': OS": lambda c: sandbox(c).update(osSku="Ubuntu"),
            "Agent pool 'sandbox': Kata isolation": lambda c: sandbox(c).update(workloadRuntime="OCIContainer"),
            "Agent pool 'sandbox': nodes": lambda c: sandbox(c).update(count=0),
            "Agent pool 'sandbox': node image": lambda c: sandbox(c).update(
                nodeImageVersion="AKSAzureLinux-V3katagen2-202608.13.9"
            ),
            "Agent pool 'sandbox': provisioning": lambda c: sandbox(c).update(provisioningState="Failed"),
        }
        for expected, change in cases.items():
            with self.subTest(expected):
                self.assertIn(expected, failed_checks(mutate(change)))

    def test_pod_subnet_networking_is_accepted_but_node_subnet_is_not(self):
        pod_subnet = compliant_cluster()
        pod_subnet["networkProfile"]["networkPluginMode"] = None
        sandbox(pod_subnet)["podSubnetId"] = "/subnets/pods"
        self.assertNotIn("Network plugin", failed_checks(pod_subnet))

        node_subnet = compliant_cluster()
        node_subnet["networkProfile"]["networkPluginMode"] = None
        self.assertIn("Network plugin", failed_checks(node_subnet))

    def test_arm_rest_casing_is_read_like_az_cli_casing(self):
        rest = compliant_cluster()
        sandbox(rest)["osSKU"] = sandbox(rest).pop("osSku")
        self.assertEqual(failed_checks(rest), set())
        sandbox(rest)["osSKU"] = "Ubuntu"
        self.assertIn("Agent pool 'sandbox': OS", failed_checks(rest))

        pod_subnet = compliant_cluster()
        pod_subnet["networkProfile"]["networkPluginMode"] = None
        sandbox(pod_subnet)["podSubnetID"] = "/subnets/pods"
        self.assertNotIn("Network plugin", failed_checks(pod_subnet))

    def test_node_image_versions_compare_by_release_not_text(self):
        self.assertEqual(preflight.parse_node_image(GOOD_IMAGE), ("AKSAzureLinux-V3katagen2", (202608, 14, 0)))
        self.assertGreater(
            preflight.parse_node_image("AKSAzureLinux-V3katagen2-202609.2.0")[1],
            preflight.parse_node_image(GOOD_IMAGE)[1],
        )
        newer = compliant_cluster()
        sandbox(newer)["nodeImageVersion"] = "AKSAzureLinux-V3katagen2-202610.1.0"
        self.assertEqual(failed_checks(newer), set())
        regular = compliant_cluster()
        sandbox(regular)["nodeImageVersion"] = "AKSAzureLinux-V3gen2-202610.1.0"
        self.assertIn("Agent pool 'sandbox': node image", failed_checks(regular))

    def test_region_must_match_the_foundry_account(self):
        self.assertEqual(failed_checks(compliant_cluster(), "West US 2"), set())
        self.assertIn("Region match", failed_checks(compliant_cluster(), "eastus"))

    def test_known_public_path_regions_warn_without_failing(self):
        cluster = compliant_cluster()
        cluster["location"] = "ukwest"
        findings = preflight.evaluate(cluster)
        self.assertEqual([f.check for f in findings if f.status == "warn"], ["Regional networking"])
        self.assertEqual(failed_checks(cluster), set())

    def test_input_is_not_mutated(self):
        cluster = compliant_cluster()
        before = copy.deepcopy(cluster)
        preflight.evaluate(cluster, "westus2")
        self.assertEqual(cluster, before)


class PreflightCliTests(unittest.TestCase):
    def run_cli(self, document, *extra):
        with TemporaryDirectory() as directory:
            path = Path(directory, "cluster.json")
            path.write_text(json.dumps(document), encoding="utf-8-sig")
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = preflight.main(["--cluster-json", str(path), *extra])
        return code, out.getvalue(), err.getvalue()

    def test_exit_codes_and_report(self):
        code, out, _ = self.run_cli(compliant_cluster(), "--foundry-location", "westus2")
        self.assertEqual(code, 0)
        self.assertIn("0 failed", out)

        broken = compliant_cluster()
        broken["oidcIssuerProfile"] = {"enabled": False}
        code, out, _ = self.run_cli(broken)
        self.assertEqual(code, 1)
        self.assertIn("[FAIL] OIDC issuer", out)

    def test_report_never_prints_resource_ids(self):
        _, out, err = self.run_cli(compliant_cluster())
        self.assertNotIn(SUBSCRIPTION, out + err)

    def test_other_json_is_rejected_with_exit_code_2(self):
        code, _, err = self.run_cli({"hello": "world"})
        self.assertEqual(code, 2)
        self.assertIn("az aks show", err)


class ManifestTests(unittest.TestCase):
    """The invariants that make this a BYO AKS deployment rather than a Lesson 4 one."""

    def test_manifest_connects_aks_and_deploys_a_container(self):
        manifest = (LESSON / "azure.yaml").read_text(encoding="utf-8")
        self.assertIn("clusterResourceId: ${AKS_RESOURCE_ID}", manifest)
        self.assertIn("remoteBuild: true", manifest)
        self.assertIn("kind: hosted", manifest)
        # Source-code deployment isn't supported on BYO AKS; an image is required.
        self.assertNotIn("codeConfiguration", manifest)
        self.assertIn("name: gpt-5.1", manifest)
        self.assertNotRegex(manifest, r"gpt-4o|gpt-4\.1|gpt-oss")

    def test_no_identifiers_or_secrets_are_committed(self):
        guid = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)
        for path in LESSON.rglob("*"):
            if path.is_file() and path.suffix in {".md", ".yaml", ".py", ".example", ""}:
                text = path.read_text(encoding="utf-8")
                self.assertIsNone(guid.search(text), f"{path.name} contains a GUID")
                self.assertNotRegex(text, r"(?i)(api[_-]?key|password|secret)\s*[:=]\s*\S{8,}", path.name)

    def test_image_follows_the_hosted_agent_contract(self):
        dockerfile = (LESSON / "agent" / "Dockerfile").read_text(encoding="utf-8")
        self.assertIn("EXPOSE 8088", dockerfile)
        self.assertIn("/readiness", dockerfile)
        self.assertIn('CMD ["python", "main.py"]', dockerfile)


class ReadmeCommandTests(unittest.TestCase):
    """Commands a learner copies and pastes in order must work together."""

    KUBECONFIG = {
        "powershell": (r"^\$env:KUBECONFIG = ", r"--file \$env:KUBECONFIG$"),
        "bash": (r'^export KUBECONFIG="', r'--file "\$KUBECONFIG"$'),
    }

    @staticmethod
    def code_blocks():
        text = (LESSON / "README.md").read_text(encoding="utf-8")
        for language, block in re.findall(r"```(\w+)\n(.*?)```", text, re.S):
            yield language, re.sub(r"[`\\]\n\s*", " ", block)

    def test_kubernetes_commands_use_the_kubeconfig_that_get_credentials_wrote(self):
        seen = set()
        for language, block in self.code_blocks():
            if not re.search(r"^(kubectl|kubelogin|az aks get-credentials)\b", block, re.M):
                continue
            with self.subTest(language=language):
                self.assertIn(language, self.KUBECONFIG, "use a powershell or bash block")
                setup, target = self.KUBECONFIG[language]
                steps = {
                    "set KUBECONFIG": re.search(setup, block, re.M),
                    "get-credentials writes it": re.search(
                        r"^az aks get-credentials\b.*" + target, block, re.M
                    ),
                    "kubelogin converts it": re.search(r"^kubelogin convert-kubeconfig\b", block, re.M),
                    "kubectl reads it": re.search(r"^kubectl\b", block, re.M),
                }
                for step, match in steps.items():
                    self.assertIsNotNone(match, f"missing step: {step}")
                positions = [match.start() for match in steps.values()]
                self.assertEqual(positions, sorted(positions), "run the steps in this order")
                seen.add(language)
        self.assertEqual(seen, set(self.KUBECONFIG), "show both PowerShell and bash")


class AgentTests(unittest.IsolatedAsyncioTestCase):
    ENV = {
        "FOUNDRY_PROJECT_ENDPOINT": "https://foundry.invalid/api/projects/test",
        "AZURE_AI_MODEL_DEPLOYMENT_NAME": "my-deployment",
    }

    def test_missing_configuration_fails_before_creating_a_client(self):
        with patch.dict(os.environ, {"AZURE_AI_MODEL_DEPLOYMENT_NAME": "x"}, clear=True):
            with self.assertRaisesRegex(ValueError, "FOUNDRY_PROJECT_ENDPOINT"):
                aks_agent.create_agent(None)

    def test_runtime_tool_reports_facts_without_claiming_a_platform(self):
        with patch.dict(os.environ, {}, clear=True):
            info = aks_agent.describe_runtime.func()
        self.assertFalse(info["kubernetes_service_env"])
        self.assertEqual(set(info), {"hostname", "python", "kubernetes_service_env"})
        with patch.dict(os.environ, {"KUBERNETES_SERVICE_HOST": "10.0.0.1"}, clear=True):
            self.assertTrue(aks_agent.describe_runtime.func()["kubernetes_service_env"])

    async def test_agent_can_start_and_pass_readiness(self):
        state = self.enterContext(TemporaryDirectory(dir=Path.cwd()))
        env = {**self.ENV, "AGENTSERVER_STATE_ROOT": state}
        with patch.dict(os.environ, env, clear=True), DefaultAzureCredential() as credential:
            agent = aks_agent.create_agent(credential)
            self.assertEqual(agent.client.model, "my-deployment")
            host = ResponsesHostServer(agent)
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=host), base_url="http://test") as client:
                self.assertEqual((await client.get("/readiness")).status_code, 200)
            await agent.client.close()


if __name__ == "__main__":
    unittest.main()
