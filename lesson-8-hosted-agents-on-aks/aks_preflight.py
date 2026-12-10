"""Check an AKS cluster against the Foundry hosted-agent (BYO AKS, preview) requirements.

Run it before you connect a cluster to Microsoft Foundry:

    python aks_preflight.py --resource-group <rg> --name <aks-name> --foundry-location <region>

or against saved ``az aks show --output json`` output, which needs no Azure access:

    python aks_preflight.py --cluster-json cluster.json

The checks come from "Prerequisites and AKS requirements (preview)" on Microsoft Learn.
They catch the settings that are expensive to change later. Passing does not guarantee that
onboarding succeeds: networking, permissions, quota and preview enablement are not checked.
Exit code: 0 = no failures, 1 = at least one failed requirement, 2 = could not read the cluster.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from typing import Any

MIN_KUBERNETES = (1, 31)
SANDBOX_LABEL = ("agents.ai.azure.com/sandbox-node", "true")
SANDBOX_IMAGE_PREFIX = "AKSAzureLinux-V3katagen2"
MIN_SANDBOX_IMAGE = (202608, 14, 0)
KATA_RUNTIME = "KataVmIsolation"
# Traffic from Foundry to the cluster uses the public network in these regions (known issue).
PUBLIC_PATH_REGIONS = frozenset(
    {"japanwest", "polandcentral", "switzerlandwest", "ukwest", "westcentralus"}
)

_IMAGE = re.compile(r"^(?P<prefix>.+)-(?P<month>\d{6})\.(?P<day>\d+)\.(?P<build>\d+)$")


@dataclass(frozen=True)
class Finding:
    check: str
    status: str  # "pass", "fail" or "warn"
    detail: str


def parse_version(value: str | None) -> tuple[int, ...] | None:
    """Return the leading numeric parts of a version such as ``1.31.2``."""
    match = re.match(r"^(\d+(?:\.\d+)*)", value or "")
    return tuple(int(part) for part in match.group(1).split(".")) if match else None


def parse_node_image(value: str | None) -> tuple[str, tuple[int, int, int]] | None:
    """Split ``AKSAzureLinux-V3katagen2-202608.14.0`` into its image family and version."""
    match = _IMAGE.match(value or "")
    if not match:
        return None
    return match["prefix"], (int(match["month"]), int(match["day"]), int(match["build"]))


def _normalise_region(value: str | None) -> str:
    return re.sub(r"[\s_-]", "", (value or "").lower())


def _first(document: dict[str, Any], *keys: str) -> Any:
    """Return the first present key; 'az aks show' and the ARM REST API differ in casing."""
    return next((document[key] for key in keys if document.get(key) is not None), None)


def _check(ok: bool, name: str, passed: str, failed: str) -> Finding:
    return Finding(name, "pass" if ok else "fail", passed if ok else failed)


def _cluster_findings(cluster: dict[str, Any], foundry_location: str | None) -> list[Finding]:
    findings: list[Finding] = []
    pools = cluster.get("agentPoolProfiles") or []
    network = cluster.get("networkProfile") or {}

    version = cluster.get("kubernetesVersion")
    parsed = parse_version(version)
    findings.append(
        _check(
            bool(parsed and parsed[:2] >= MIN_KUBERNETES),
            "Kubernetes version",
            f"{version} meets the 1.31 minimum",
            f"{version or 'unknown'} is below 1.31; upgrade the cluster",
        )
    )

    sku = (cluster.get("sku") or {}).get("name")
    findings.append(
        _check(
            sku != "Automatic",
            "AKS Standard",
            f"SKU {sku or 'Base'} is supported",
            "AKS Automatic isn't supported in the preview; use an AKS Standard cluster",
        )
    )

    plugin = network.get("networkPlugin")
    mode = network.get("networkPluginMode")
    pod_subnet = any(_first(pool, "podSubnetId", "podSubnetID") for pool in pools)
    supported_cni = plugin == "azure" and (mode == "overlay" or pod_subnet)
    shape = f"{plugin or 'none'}{'/' + mode if mode else ''}"
    findings.append(
        _check(
            supported_cni,
            "Network plugin",
            "Azure CNI Overlay" if mode == "overlay" else "Azure CNI Pod Subnet",
            f"{shape} isn't supported; use Azure CNI Overlay or Azure CNI Pod Subnet "
            "(kubenet and Azure CNI Node Subnet fail)",
        )
    )

    policy = network.get("networkPolicy")
    findings.append(
        _check(
            bool(policy) and policy != "none",
            "Network policy",
            f"{policy} network policy is enabled",
            "Network policy is not enabled on the cluster",
        )
    )

    identity = (cluster.get("identity") or {}).get("type") or ""
    service_principal = (cluster.get("servicePrincipalProfile") or {}).get("clientId")
    managed = "assigned" in identity.lower() and service_principal in (None, "", "msi")
    findings.append(
        _check(
            managed,
            "Cluster identity",
            f"Managed identity ({identity})",
            "The cluster uses a service principal; recreate it with a managed identity",
        )
    )

    oidc = bool((cluster.get("oidcIssuerProfile") or {}).get("enabled"))
    findings.append(
        _check(oidc, "OIDC issuer", "Enabled", "Enable the OIDC issuer (--enable-oidc-issuer)")
    )
    workload = bool(((cluster.get("securityProfile") or {}).get("workloadIdentity") or {}).get("enabled"))
    findings.append(
        _check(
            workload,
            "Workload Identity",
            "Enabled",
            "Enable Workload Identity (--enable-workload-identity)",
        )
    )

    state = cluster.get("provisioningState")
    findings.append(
        _check(
            state == "Succeeded",
            "Cluster provisioning",
            "Succeeded",
            f"State is {state or 'unknown'}; wait for Succeeded before onboarding",
        )
    )

    findings.extend(_pool_findings(pools))
    findings.extend(_region_findings(cluster.get("location"), foundry_location))
    return findings


def _pool_findings(pools: list[dict[str, Any]]) -> list[Finding]:
    key, value = SANDBOX_LABEL
    sandbox = [pool for pool in pools if (pool.get("nodeLabels") or {}).get(key) == value]
    if not sandbox:
        return [
            Finding(
                "Dedicated agent pool",
                "fail",
                f"No node pool has the label {key}={value}; add a Kata sandbox pool with it",
            )
        ]

    findings: list[Finding] = []
    for pool in sandbox:
        name = pool.get("name", "?")
        prefix = f"Agent pool '{name}'"
        findings.append(
            _check(
                pool.get("mode") == "User",
                f"{prefix}: mode",
                "User mode",
                f"Mode is {pool.get('mode')}; the agent pool must be a User pool",
            )
        )
        os_sku = _first(pool, "osSku", "osSKU")
        findings.append(
            _check(
                pool.get("osType", "Linux") == "Linux" and str(os_sku or "").startswith("AzureLinux"),
                f"{prefix}: OS",
                "Azure Linux",
                f"OS is {os_sku or pool.get('osType')}; use Azure Linux",
            )
        )
        findings.append(
            _check(
                pool.get("workloadRuntime") == KATA_RUNTIME,
                f"{prefix}: Kata isolation",
                f"workloadRuntime {KATA_RUNTIME}",
                f"workloadRuntime is {pool.get('workloadRuntime')}; create the pool with {KATA_RUNTIME}",
            )
        )
        count = pool.get("count") or pool.get("minCount") or 0
        findings.append(
            _check(count >= 1, f"{prefix}: nodes", f"{count} node(s)", "The pool has no nodes")
        )
        findings.append(_image_finding(prefix, pool.get("nodeImageVersion")))
        findings.append(
            _check(
                pool.get("provisioningState") == "Succeeded",
                f"{prefix}: provisioning",
                "Succeeded",
                f"State is {pool.get('provisioningState') or 'unknown'}",
            )
        )
    return findings


def _image_finding(prefix: str, image: str | None) -> Finding:
    parsed = parse_node_image(image)
    required = f"{SANDBOX_IMAGE_PREFIX}-{MIN_SANDBOX_IMAGE[0]}.{MIN_SANDBOX_IMAGE[1]}.{MIN_SANDBOX_IMAGE[2]}"
    name = f"{prefix}: node image"
    if not parsed or parsed[0] != SANDBOX_IMAGE_PREFIX:
        return Finding(name, "fail", f"{image or 'unknown'} isn't a Kata image; need {required} or later")
    if parsed[1] < MIN_SANDBOX_IMAGE:
        return Finding(name, "fail", f"{image} is older than {required}; upgrade the node image")
    return Finding(name, "pass", f"{image} (minimum {required})")


def _region_findings(location: str | None, foundry_location: str | None) -> list[Finding]:
    findings: list[Finding] = []
    region = _normalise_region(location)
    if foundry_location:
        wanted = _normalise_region(foundry_location)
        findings.append(
            _check(
                region == wanted,
                "Region match",
                f"Cluster and Foundry account are both in {region}",
                f"Cluster is in {region or 'unknown'} but the Foundry account is in {wanted}; "
                "they must share a region",
            )
        )
    if region in PUBLIC_PATH_REGIONS:
        findings.append(
            Finding(
                "Regional networking",
                "warn",
                f"In {region}, traffic from Foundry to the cluster uses the public network "
                "(known issue), even with a custom virtual network",
            )
        )
    return findings


def evaluate(cluster: dict[str, Any], foundry_location: str | None = None) -> list[Finding]:
    """Return one finding per requirement for an ``az aks show`` document."""
    if not isinstance(cluster, dict) or "agentPoolProfiles" not in cluster:
        raise ValueError("Expected the JSON output of 'az aks show' (no agentPoolProfiles found)")
    return _cluster_findings(cluster, foundry_location)


def load_cluster(args: argparse.Namespace) -> dict[str, Any]:
    if args.cluster_json:
        with open(args.cluster_json, encoding="utf-8-sig") as handle:
            return json.load(handle)
    az = shutil.which("az")
    if not az:
        raise RuntimeError("Azure CLI ('az') was not found on PATH; use --cluster-json instead")
    command = [az, "aks", "show", "--resource-group", args.resource_group, "--name", args.name, "--output", "json"]
    if args.subscription:
        command += ["--subscription", args.subscription]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode:
        raise RuntimeError(f"az aks show failed: {result.stderr.strip().splitlines()[-1:] or 'no error output'}")
    return json.loads(result.stdout)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--cluster-json", help="Saved output of 'az aks show --output json'")
    source.add_argument("--resource-group", help="Resource group of the cluster (calls 'az aks show')")
    parser.add_argument("--name", help="AKS cluster name (required with --resource-group)")
    parser.add_argument("--subscription", help="Subscription name or ID for 'az aks show'")
    parser.add_argument("--foundry-location", help="Region of the Foundry account, for the region-match check")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.resource_group and not args.name:
        parser.error("--name is required with --resource-group")
    try:
        cluster = load_cluster(args)
        findings = evaluate(cluster, args.foundry_location)
    except (OSError, RuntimeError, ValueError) as error:
        print(f"Could not check the cluster: {error}", file=sys.stderr)
        return 2

    labels = {"pass": "PASS", "fail": "FAIL", "warn": "WARN"}
    print(f"AKS preflight for cluster '{cluster.get('name', '?')}'")
    for finding in findings:
        print(f"[{labels[finding.status]}] {finding.check}: {finding.detail}")
    failures = sum(finding.status == "fail" for finding in findings)
    warnings = sum(finding.status == "warn" for finding in findings)
    print(f"{len(findings) - failures - warnings} passed, {failures} failed, {warnings} warning(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
