#!/usr/bin/env python3
"""Validate local task workflow configuration and render a Markdown prompt.

This script intentionally performs no network requests and executes no tasks.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_PATH = ROOT / "templates" / "workflow.md"
PLACEHOLDER = "REPLACE_ME"
SECRET_KEY = re.compile(r"(?i)(password|passwd|secret|token|api[_-]?key|credentials?|private[_-]?key)")


class ConfigError(ValueError):
    """Invalid or incomplete local workflow configuration."""


def require_mapping(parent: Dict[str, Any], name: str) -> Dict[str, Any]:
    value = parent.get(name)
    if not isinstance(value, dict):
        raise ConfigError(f"{name} must be an object")
    return value


def require_text(parent: Dict[str, Any], name: str) -> str:
    value = parent.get(name)
    if not isinstance(value, str) or not value.strip():
        raise ConfigError(f"{name} must be a non-empty string")
    return value


def require_boolean(parent: Dict[str, Any], name: str) -> None:
    if not isinstance(parent.get(name), bool):
        raise ConfigError(f"{name} must be true or false")


def inspect_values(node: Any, allow_example: bool) -> None:
    if isinstance(node, dict):
        for key, value in node.items():
            if SECRET_KEY.search(str(key)):
                raise ConfigError("credential-like configuration keys are not allowed")
            inspect_values(value, allow_example)
    elif isinstance(node, list):
        for value in node:
            inspect_values(value, allow_example)
    elif isinstance(node, str):
        if PLACEHOLDER in node and not allow_example:
            raise ConfigError("replace every REPLACE_ME value before use")


def validate_config(config: Dict[str, Any], allow_example: bool = False) -> None:
    if not isinstance(config, dict):
        raise ConfigError("configuration must be a JSON object")

    inspect_values(config, allow_example)
    require_text(config, "workflow_name")

    source = require_mapping(config, "task_source")
    for name in ("connector", "collection_ref", "read_method", "update_method"):
        require_text(source, name)
    fields = require_mapping(source, "fields")
    for name in ("id", "title", "requirement", "state", "repository", "evidence"):
        require_text(fields, name)

    states = require_mapping(config, "state_map")
    values = [require_text(states, name) for name in
              ("queued", "in_progress", "testing", "ready_for_review", "blocked")]
    if len(values) != len(set(values)):
        raise ConfigError("state_map values must be distinct")

    repositories = config.get("repositories")
    if not isinstance(repositories, list) or not repositories:
        raise ConfigError("repositories must be a non-empty list")
    keys = []
    for repo in repositories:
        if not isinstance(repo, dict):
            raise ConfigError("repository entries must be objects")
        keys.append(require_text(repo, "key"))
        for name in ("workspace", "branch_prefix", "test_command", "review_method"):
            require_text(repo, name)
    if len(keys) != len(set(keys)):
        raise ConfigError("repository keys must be distinct")

    verification = require_mapping(config, "verification")
    if verification.get("allowed_environment") != "test":
        raise ConfigError("the workflow permits test environments only")
    for name in ("environment_ref", "test_deploy_method", "screenshot_method", "feedback_method"):
        require_text(verification, name)

    policy = require_mapping(config, "policy")
    limit = policy.get("max_tasks_per_run")
    if type(limit) is not int or not 1 <= limit <= 100:
        raise ConfigError("max_tasks_per_run must be an integer from 1 to 100")
    for name in ("parallel_tasks", "atomic_claim_supported", "allow_commit",
                 "allow_push", "allow_test_deploy", "allow_evidence_upload"):
        require_boolean(policy, name)
    if policy["parallel_tasks"] and not policy["atomic_claim_supported"]:
        raise ConfigError("parallel tasks require explicit atomic claim support")


def render(config: Dict[str, Any], allow_example: bool = False) -> str:
    validate_config(config, allow_example=allow_example)
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    if template.count("{{WORKFLOW_NAME}}") != 1 or template.count("{{CONFIG_JSON}}") != 1:
        raise ConfigError("invalid workflow template placeholders")
    # Prevent config values from closing the Markdown code block.
    payload = json.dumps(config, indent=2, ensure_ascii=False).replace("`", r"\u0060")
    name = " ".join(config["workflow_name"].split())
    return template.replace("{{WORKFLOW_NAME}}", name).replace("{{CONFIG_JSON}}", payload)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True, help="local JSON workflow configuration")
    parser.add_argument("--output", type=Path, help="write rendered Markdown to this local file")
    parser.add_argument("--check", action="store_true", help="validate only")
    parser.add_argument("--allow-example", action="store_true", help="allow placeholder values for offline preview")
    args = parser.parse_args()
    if args.check and args.output:
        parser.error("--check cannot be combined with --output")
    try:
        config = json.loads(args.config.read_text(encoding="utf-8"))
        output = render(config, allow_example=args.allow_example)
        if args.check:
            print("Configuration valid. No external actions performed.")
        elif args.output:
            args.output.write_text(output, encoding="utf-8")
            print(f"Rendered local workflow: {args.output}")
        else:
            print(output, end="")
    except (OSError, json.JSONDecodeError, ConfigError) as exc:
        print(f"Configuration/rendering failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
