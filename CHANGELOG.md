# Changelog

## 1.11.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.10.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.9.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.8.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.7.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.6.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.5.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

### Changed
- `validate_marketplace.py` resolves the repository root from its own location instead of a
  hardcoded absolute path, and compares `lspServers` field by field.
- Invalid JSON now reports file, line and column.

### Added
- `tests/test_validate_marketplace.py` covering pass, drift, missing-file and invalid-JSON cases.

## 1.4.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.3.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.2.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.1.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.0.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

All notable changes to this marketplace will be documented in this file.

## [Unreleased]

### Added
- Initial marketplace skeleton with `marketplace.json`, `README.md`, and plugin directory structure
- TypeScript LSP plugin (`typescript-lsp`) using `typescript-language-server`
- Vue/Volar LSP plugin (`vue-volar-lsp`) using `@vue/language-server` per issue #232
- Python LSP plugin (`pyright-lsp`) using `pyright-langserver`
- Go LSP plugin (`gopls-lsp`) using `gopls`
- Rust LSP plugin (`rust-analyzer-lsp`) using `rust-analyzer`
- C/C++ LSP plugin (`clangd-lsp`) using `clangd`
- PHP LSP plugin (`php-lsp`) using `phpactor`
- Swift LSP plugin (`swift-lsp`) using `sourcekit-lsp`
- Kotlin LSP plugin (`kotlin-lsp`) using `kotlin-language-server`
- C# LSP plugin (`csharp-lsp`) using `csharp-lsp` (OmniSharp)
- Java LSP plugin (`jdtls-lsp`) using `jdtls` (Eclipse JDT Language Server)
- Lua LSP plugin (`lua-lsp`) using `lua-language-server`

### Fixed
- All 12 LSP plugins now include `.lsp.json` configuration files (fixes issue #379)
- `marketplace.json` `lspServers` configurations match `.lsp.json` files for all plugins

### Added
- Marketplace validation script (`validate_marketplace.py`) to verify consistency


## [1.7.1] - 2026-12-06

### Changed
- `validate_marketplace.py` now validates that each LSP server configuration has a non-empty `command` field

### Added
- `tests/test_validate_marketplace.py::test_server_command_required` test case for command field validation

## [1.0.0] - 2026-10-31
Initial release of the official Claude Code Plugins marketplace with 12 LSP plugins.

