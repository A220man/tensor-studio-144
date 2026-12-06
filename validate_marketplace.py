#!/usr/bin/env python3
"""Validate marketplace.json consistency with plugin directories.

Checks that every plugin directory carries a README.md and a .lsp.json, that
marketplace entries and directories agree, and that each lspServers block
describes the same command, arguments, extension map, transport and
options in both places. Reports JSON syntax errors with file, line and
column so CI output points at the offending byte.
"""

import json
import os
import sys


def _load_json(path, label, errors):
    """Load JSON, recording a located error instead of raising."""
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError:
        errors.append(f"Missing {label}: {os.path.basename(path)}")
    except json.JSONDecodeError as e:
        errors.append(f"{label} is invalid JSON at line {e.lineno}, column {e.colno}: {e.msg}")
    except OSError as e:
        errors.append(f"Cannot read {label} {path}: {e}")
    return None


def _diff(label, expected, actual, path, errors):
    """Compare two lspServers definitions field by field."""
    if expected == actual:
        return
    for key in sorted(set(expected) | set(actual)):
        if expected.get(key) != actual.get(key):
            errors.append(
                f"{label} mismatch for {path}.{key}: "
                f"marketplace={expected.get(key)!r}, .lsp.json={actual.get(key)!r}"
            )


def validate_marketplace(repo_root=None):
    if repo_root is None:
        repo_root = os.path.dirname(os.path.abspath(__file__))
    marketplace_path = os.path.join(repo_root, "marketplace.json")
    plugins_dir = os.path.join(repo_root, "plugins")

    errors = []
    warnings = []

    # Load marketplace.json
    marketplace = _load_json(marketplace_path, "marketplace.json", errors)
    if marketplace is None:
        for e in errors:
            print(f"Error: {e}", file=sys.stderr)
        return 1

    # Check schemaVersion
    if marketplace.get("schemaVersion") != 1:
        errors.append(f"Expected schemaVersion 1, got {marketplace.get('schemaVersion')}")

    # Get plugin directories (all directories, not just -lsp)
    plugin_dirs = [
        d for d in os.listdir(plugins_dir)
        if os.path.isdir(os.path.join(plugins_dir, d))
    ]

    marketplace_plugins = {p["name"]: p for p in marketplace.get("plugins", [])}

    # Check each plugin directory has .lsp.json and README.md
    for plugin_dir in plugin_dirs:
        lsp_path = os.path.join(plugins_dir, plugin_dir, ".lsp.json")
        readme_path = os.path.join(plugins_dir, plugin_dir, "README.md")

        if not os.path.exists(lsp_path):
            errors.append(f"Missing .lsp.json: {plugin_dir}/.lsp.json")
        if not os.path.exists(readme_path):
            errors.append(f"Missing README.md: {plugin_dir}")

        # Check marketplace entry exists
        if plugin_dir not in marketplace_plugins:
            errors.append(f"Plugin directory {plugin_dir} not found in marketplace.json")
        else:
            # Compare lspServers field by field
            mkt_servers = marketplace_plugins[plugin_dir].get("lspServers", {})
            lsp_config = _load_json(lsp_path, f"{plugin_dir}/.lsp.json", errors)
            if lsp_config is None:
                continue
            lsp_servers = lsp_config.get("lspServers", {})
            if set(mkt_servers) != set(lsp_servers):
                errors.append(
                    f"lspServers mismatch for {plugin_dir}: "
                    f"marketplace={sorted(mkt_servers)}, .lsp.json={sorted(lsp_servers)}"
                )
            # Check each server has a non-empty command field
            for server_name in sorted(set(mkt_servers) & set(lsp_servers)):
                server_config = lsp_servers.get(server_name, {})
                command = server_config.get("command")
                if not command:
                    errors.append(
                        f"Server {server_name} in {plugin_dir}/.lsp.json "
                        f"is missing or has an empty 'command' field"
                    )
            for server in sorted(set(mkt_servers) & set(lsp_servers)):
                _diff(
                    plugin_dir,
                    mkt_servers[server],
                    lsp_servers[server],
                    server,
                    errors,
                )

    # Check for marketplace entries without plugin directories
    for name in marketplace_plugins:
        if name not in plugin_dirs:
            warnings.append(f"Marketplace entry {name} has no corresponding plugin directory")

    # Report
    for w in warnings:
        print(f"Warning: {w}", file=sys.stderr)

    for e in errors:
        print(f"Error: {e}", file=sys.stderr)

    if not errors and not warnings:
        print("Validation passed: marketplace.json is consistent with plugin directories")
        return 0
    elif not errors:
        print("Validation passed with warnings (see above)")
        return 0
    else:
        print(f"\nValidation failed: {len(errors)} error(s)", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(validate_marketplace())
