#!/usr/bin/env python3
"""Offline validator for ComfyUI-API429 workflow JSON and image batch cost calculation.

Verifies:
1. workflow-nano-banana-2-api429.json contains zero hardcoded API keys or JWTs.
2. Node graph topology connects API429NanoBananaGenerate (gemini-3.1-flash-image, 1024x1024) to SaveImage.
3. Deterministic batch cost calculation for gemini-3.1-flash-image ($0.0201 at 1K, $0.0303 at 2K, $0.0453 at 4K)
   and gemini-nano-banana-3 ($0.01008 at 1K, $0.01512 at 2K, $0.0339 at 4K, $0.10206 at 8K).
"""
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import re
from typing import Any

WORKFLOW_PATH = Path(__file__).resolve().parent / "workflow-nano-banana-2-api429.json"

NANO_BANANA_2_RATES_USD: dict[str, Decimal] = {
    "1K": Decimal("0.0201"),
    "2K": Decimal("0.0303"),
    "4K": Decimal("0.0453"),
}

NANO_BANANA_3_RATES_USD: dict[str, Decimal] = {
    "1K": Decimal("0.01008"),
    "2K": Decimal("0.01512"),
    "4K": Decimal("0.0339"),
    "8K": Decimal("0.10206"),
}

SECRET_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bsk-[A-Za-z0-9_-]{8,}"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
)


def scan_for_secrets(obj: Any, path: str = "$") -> list[str]:
    """Recursively inspect JSON values for accidental secret strings."""
    findings: list[str] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            findings.extend(scan_for_secrets(v, f"{path}.{k}"))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            findings.extend(scan_for_secrets(item, f"{path}[{idx}]"))
    elif isinstance(obj, str):
        for pat in SECRET_PATTERNS:
            if pat.search(obj):
                findings.append(f"Hardcoded secret pattern matched at {path}")
    return findings


def validate_comfyui_workflow(workflow: dict[str, Any]) -> dict[str, Any]:
    """Validate node graph structure, model settings, and credential safety."""
    secret_hits = scan_for_secrets(workflow)
    if secret_hits:
        raise ValueError("; ".join(secret_hits))

    nodes = workflow.get("nodes")
    links = workflow.get("links")
    if not isinstance(nodes, list) or len(nodes) < 2:
        raise ValueError("Workflow must contain at least 2 nodes.")
    if not isinstance(links, list) or len(links) < 1:
        raise ValueError("Workflow must contain at least 1 graph link.")

    node_by_id: dict[int, dict[str, Any]] = {}
    for node in nodes:
        if not isinstance(node, dict) or not isinstance(node.get("id"), int):
            raise ValueError("Every ComfyUI node must be an object with an integer 'id'.")
        node_id = node["id"]
        if node_id in node_by_id:
            raise ValueError(f"Duplicate node id: {node_id}")
        node_by_id[node_id] = node

    gen_nodes = [n for n in nodes if n.get("type") == "API429NanoBananaGenerate"]
    save_nodes = [n for n in nodes if n.get("type") == "SaveImage"]
    if len(gen_nodes) != 1:
        raise ValueError("Expected exactly one API429NanoBananaGenerate node.")
    if len(save_nodes) != 1:
        raise ValueError("Expected exactly one SaveImage node.")

    gen_node = gen_nodes[0]
    widgets = gen_node.get("widgets_values", [])
    if not isinstance(widgets, list) or "gemini-3.1-flash-image" not in widgets or "1024x1024" not in widgets:
        raise ValueError(
            "API429NanoBananaGenerate widgets_values must configure 'gemini-3.1-flash-image' at '1024x1024'."
        )

    props = gen_node.get("properties", {})
    if props.get("api_key_source") != "env:API429_API_KEY":
        raise ValueError("API429NanoBananaGenerate must read credentials from env:API429_API_KEY.")

    # Verify link [link_id, origin_node_id, origin_slot, target_node_id, target_slot, type]
    link = links[0]
    if not isinstance(link, list) or len(link) != 6:
        raise ValueError("ComfyUI link entry must be a 6-element array.")
    link_id, src_id, src_slot, dst_id, dst_slot, link_type = link
    if src_id != gen_node["id"] or dst_id != save_nodes[0]["id"] or link_type != "IMAGE":
        raise ValueError("Link 1 must connect API429NanoBananaGenerate IMAGE output to SaveImage input.")

    return {
        "node_count": len(nodes),
        "link_count": len(links),
        "model": "gemini-3.1-flash-image",
        "size": "1024x1024",
        "link_verified": f"{src_id}:{src_slot} -> {dst_id}:{dst_slot} ({link_type}, id={link_id})",
    }


def calculate_nano_banana_2_cost(resolution_tier: str, count: int) -> Decimal:
    """Return exact USD batch cost for gemini-3.1-flash-image at 1K, 2K, or 4K."""
    if resolution_tier not in NANO_BANANA_2_RATES_USD:
        raise KeyError(f"Unsupported resolution tier '{resolution_tier}'. Expected 1K, 2K, or 4K.")
    if count <= 0:
        raise ValueError("Image count must be a positive integer.")
    total = NANO_BANANA_2_RATES_USD[resolution_tier] * Decimal(count)
    return f"{total.quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP):.4f}"


def calculate_nano_banana_3_cost(resolution_tier: str, count: int = 1) -> str:
    """Return exact USD batch cost for gemini-nano-banana-3 at 1K, 2K, 4K, or 8K."""
    if resolution_tier not in NANO_BANANA_3_RATES_USD:
        raise KeyError(
            f"Unsupported resolution tier '{resolution_tier}'. Expected 1K, 2K, 4K, or 8K."
        )
    if count <= 0:
        raise ValueError("Image count must be a positive integer.")
    total = NANO_BANANA_3_RATES_USD[resolution_tier] * Decimal(count)
    return format(total.normalize(), "f")


def run_offline_verification() -> dict[str, Any]:
    raw_json = WORKFLOW_PATH.read_text(encoding="utf-8")
    workflow_data = json.loads(raw_json)
    graph_report = validate_comfyui_workflow(workflow_data)

    # Verify negative secret detection
    secret_detected = False
    try:
        validate_comfyui_workflow(
            {
                "nodes": workflow_data["nodes"],
                "links": workflow_data["links"],
                " leaked_key": "sk-" + "live_secret_key_999999",
            }
        )
    except ValueError:
        secret_detected = True
    assert secret_detected, "Expected hardcoded secret detector to reject sk- token"

    # Verify Nano Banana 2 tier pricing ($0.0201 at 1K, $0.0303 at 2K, $0.0453 at 4K)
    cost_1k = calculate_nano_banana_2_cost("1K", 1)
    cost_2k = calculate_nano_banana_2_cost("2K", 1)
    cost_4k = calculate_nano_banana_2_cost("4K", 1)
    assert cost_1k == "0.0201"
    assert cost_2k == "0.0303"
    assert cost_4k == "0.0453"

    # Verify Nano Banana 3 tier pricing ($0.01008 at 1K, $0.01512 at 2K, $0.0339 at 4K, $0.10206 at 8K)
    nb3_1k = calculate_nano_banana_3_cost("1K", 1)
    nb3_2k = calculate_nano_banana_3_cost("2K", 1)
    nb3_4k = calculate_nano_banana_3_cost("4K", 1)
    nb3_8k = calculate_nano_banana_3_cost("8K", 1)
    assert nb3_1k == "0.01008"
    assert nb3_2k == "0.01512"
    assert nb3_4k == "0.0339"
    assert nb3_8k == "0.10206"

    return {
        "ok": True,
        "workflow": graph_report,
        "rates_verified": {
            "gemini_3_1_flash_image_1k_usd": cost_1k,
            "gemini_3_1_flash_image_2k_usd": cost_2k,
            "gemini_3_1_flash_image_4k_usd": cost_4k,
            "gemini_nano_banana_3_1k_usd": nb3_1k,
            "gemini_nano_banana_3_2k_usd": nb3_2k,
            "gemini_nano_banana_3_4k_usd": nb3_4k,
            "gemini_nano_banana_3_8k_usd": nb3_8k,
        },
        "network_calls": 0,
    }


if __name__ == "__main__":
    report = run_offline_verification()
    print(json.dumps(report, indent=2, sort_keys=True))
