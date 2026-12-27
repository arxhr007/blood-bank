# Checks, tests and builds every tool into bin\. Tools build one at a time: Blood refuses
# parallel builds in one workspace.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
function Invoke-Blood { & blood @args; if ($LASTEXITCODE -ne 0) { throw "blood $args failed" } }
Invoke-Blood check
Invoke-Blood lint
Invoke-Blood test
New-Item -ItemType Directory -Force bin | Out-Null
foreach ($tool in Get-ChildItem tools -Directory) {
    Invoke-Blood build "$($tool.Name).main" -o "bin\$($tool.Name).exe"
}
