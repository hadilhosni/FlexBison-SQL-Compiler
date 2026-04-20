Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$mcpPath = "C:\Users\DIL PC\Downloads\Windows-MCP-main"

if (-not (Test-Path $mcpPath)) {
    throw "Windows-MCP path not found: $mcpPath"
}

Set-Location $mcpPath
uv sync
uv run windows-mcp
