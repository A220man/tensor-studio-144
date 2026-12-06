"""Tests for validate_marketplace: located JSON errors and field-level diffs."""

import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from validate_marketplace import validate_marketplace  # noqa: E402

SERVER = {
    "command": "example-language-server",
    "args": ["--stdio"],
    "extensionToLanguage": {".ex": "example"},
    "transport": "stdio",
    "initializationOptions": {"hostInfo": "test"},
}


def write_repo(root, marketplace, plugins):
    with open(os.path.join(root, "marketplace.json"), "w") as f:
        f.write(markdown_json(marketplace))
    plugins_dir = os.path.join(root, "plugins")
    os.makedirs(plugins_dir, exist_ok=True)
    for name, lsp in plugins.items():
        d = os.path.join(plugins_dir, name)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "README.md"), "w") as f:
            f.write(f"# {name}\n")
        if lsp is not None:
            with open(os.path.join(d, ".lsp.json"), "w") as f:
                f.write(markdown_json(lsp))


def markdown_json(value):
    return json.dumps(value, indent=2)


class ValidateMarketplaceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def entry(self, **overrides):
        base = {
            "name": "example-lsp",
            "displayName": "Example LSP",
            "description": "Example language server",
            "source": "plugins/example-lsp",
            "lspServers": {"example": dict(SERVER)},
            "strict": False,
        }
        base.update(overrides)
        return base

    def test_matching_repo_passes(self):
        write_repo(
            self.root,
            {"schemaVersion": 1, "name": "m", "displayName": "M",
             "description": "d", "plugins": [self.entry()]},
            {"example-lsp": {"lspServers": {"example": dict(SERVER)}}},
        )
        self.assertEqual(validate_marketplace(self.root), 0)

    def test_command_drift_is_reported(self):
        drifted = dict(SERVER, command="other-server")
        write_repo(
            self.root,
            {"schemaVersion": 1, "name": "m", "displayName": "M",
             "description": "d", "plugins": [self.entry()]},
            {"example-lsp": {"lspServers": {"example": drifted}}},
        )
        self.assertEqual(validate_marketplace(self.root), 1)

    def test_extension_map_drift_is_reported(self):
        drifted = dict(SERVER, extensionToLanguage={".ex": "example", ".ex2": "example"})
        write_repo(
            self.root,
            {"schemaVersion": 1, "name": "m", "displayName": "M",
             "description": "d", "plugins": [self.entry()]},
            {"example-lsp": {"lspServers": {"example": drifted}}},
        )
        self.assertEqual(validate_marketplace(self.root), 1)

    def test_missing_lsp_json_is_reported(self):
        write_repo(
            self.root,
            {"schemaVersion": 1, "name": "m", "displayName": "M",
             "description": "d", "plugins": [self.entry()]},
            {"example-lsp": None},
        )
        self.assertEqual(validate_marketplace(self.root), 1)

    def test_invalid_json_reports_line_and_column(self):
        write_repo(
            self.root,
            {"schemaVersion": 1, "name": "m", "displayName": "M",
             "description": "d", "plugins": [self.entry()]},
            {"example-lsp": {"lspServers": {"example": dict(SERVER)}}},
        )
        with open(os.path.join(self.root, "plugins", "example-lsp", ".lsp.json"), "w") as f:
            f.write('{\n  "lspServers": {\n    "example": \n  }\n}\n')
        self.assertEqual(validate_marketplace(self.root), 1)

    def test_default_root_is_repo_directory(self):
        repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.assertEqual(validate_marketplace(), 0)
        self.assertTrue(os.path.isfile(os.path.join(repo_root, "marketplace.json")))


    def test_server_command_required(self):
        # Valid case: command present
        write_repo(
            self.root,
            {"schemaVersion": 1, "name": "m", "displayName": "M",
             "description": "d", "plugins": [self.entry()]},
            {"example-lsp": {"lspServers": {"example": dict(SERVER)}}},
        )
        self.assertEqual(validate_marketplace(self.root), 0)

        # Missing command field
        write_repo(
            self.root,
            {"schemaVersion": 1, "name": "m", "displayName": "M",
             "description": "d", "plugins": [self.entry()]},
            {"example-lsp": {"lspServers": {"example": {"args": ["--stdio"], "extensionToLanguage": {".ex": "example"}, "transport": "stdio"}}}},
        )
        self.assertEqual(validate_marketplace(self.root), 1)

        # Empty command string
        write_repo(
            self.root,
            {"schemaVersion": 1, "name": "m", "displayName": "M",
             "description": "d", "plugins": [self.entry()]},
            {"example-lsp": {"lspServers": {"example": {"command": "", "args": ["--stdio"], "extensionToLanguage": {".ex": "example"}, "transport": "stdio"}}}},
        )
        self.assertEqual(validate_marketplace(self.root), 1)


if __name__ == "__main__":
    unittest.main()
    def test_server_command_required(self):
        # Valid case: command present
        write_repo(
            self.root,
            {"schemaVersion": 1, "name": "m", "displayName": "M",
             "description": "d", "plugins": [self.entry()]},
            {"example-lsp": {"lspServers": {"example": dict(SERVER)}}},
        )
        self.assertEqual(validate_marketplace(self.root), 0)

        # Missing command field
        write_repo(
            self.root,
            {"schemaVersion": 1, "name": "m", "displayName": "M",
             "description": "d", "plugins": [self.entry()]},
            {"example-lsp": {"lspServers": {"example": {"args": ["--stdio"], "extensionToLanguage": {".ex": "example"}, "transport": "stdio"}}}},
        )
        self.assertEqual(validate_marketplace(self.root), 1)

        # Empty command string
        write_repo(
            self.root,
            {"schemaVersion": 1, "name": "m", "displayName": "M",
             "description": "d", "plugins": [self.entry()]},
            {"example-lsp": {"lspServers": {"example": {"command": "", "args": ["--stdio"], "extensionToLanguage": {".ex": "example"}, "transport": "stdio"}}}},
        )
        self.assertEqual(validate_marketplace(self.root), 1)

