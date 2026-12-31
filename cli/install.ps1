<#
.SYNOPSIS
    Quick PowerShell wrapper for CodeBeauty CLI on Windows.
.EXAMPLE
    .\cli\install.ps1 -Target E:\code\MyProject -Lang auto -Tools agents,cursor -Toolchain
#>
param(
    [string]$Target = ".",
    [string[]]$Lang = @("auto"),
    [string[]]$Tools = @("agents"),
    [switch]$Toolchain,
    [switch]$DryRun,
    [switch]$Force
)

$ErrorActionPreference = "Stop"
$CliPath = Join-Path $PSScriptRoot "codebeauty.py"

$LangArg = ($Lang -join ",")
$ToolsArg = ($Tools -join ",")
$ArgsList = @($CliPath, "init", "--target", $Target, "--lang", $LangArg, "--tools", $ToolsArg)
if ($Toolchain) { $ArgsList += "--toolchain" }
if ($DryRun) { $ArgsList += "--dry-run" }
if ($Force) { $ArgsList += "--force" }

& python @ArgsList
exit $LASTEXITCODE
