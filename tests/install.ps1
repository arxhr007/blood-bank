# Installs dist\ from a local web server into a throwaway folder and checks every step. Run package.sh first.
# It puts your PATH back as it was.
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot)
$key = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey('Environment', $true)
$before = [string]$key.GetValue('Path', '', 'DoNotExpandEnvironmentNames')
$kind = if ($key.GetValueNames() -contains 'Path') { $key.GetValueKind('Path') } else { $null }
$real = $env:LOCALAPPDATA
$env:LOCALAPPDATA = Join-Path $env:TEMP ('bank ' + [Guid]::NewGuid().ToString('N').Substring(0, 8))
New-Item -ItemType Directory $env:LOCALAPPDATA | Out-Null
# The short form (BANK12~1), where the disk has them: the same folder must be recognised either way.
$env:LOCALAPPDATA = (New-Object -ComObject Scripting.FileSystemObject).GetFolder($env:LOCALAPPDATA).ShortPath
$port = Get-Random -Minimum 20000 -Maximum 40000
$server = Start-Process python -ArgumentList '-m', 'http.server', $port, '--bind', '127.0.0.1', '--directory', 'dist' -PassThru -WindowStyle Hidden
$env:BLOOD_BANK_FROM = "http://127.0.0.1:$port"
$failed = 0
function Check($name, [scriptblock]$test) {
    $ok = $false
    $why = ''
    try { $ok = [bool](& $test) } catch { $why = $_ }
    if ($ok) { "ok   $name" } else { "FAIL $name $why"; $script:failed = 1 }
}
$root = "$env:LOCALAPPDATA\blood-bank"
$bank = "$root\bin\blood-bank.cmd"
try {
    foreach ($i in 1..50) { try { Invoke-WebRequest -UseBasicParsing "$env:BLOOD_BANK_FROM/SHA256SUMS.txt" | Out-Null; break } catch { Start-Sleep -Milliseconds 100 } }
    Check 'installs' { Get-Content -Raw install.ps1 | Invoke-Expression; Test-Path "$root\bin\bhead.exe" }
    Check 'every tool starts' { -not (Get-ChildItem "$root\bin\*.exe" | Where-Object { & $_.FullName --help | Out-Null; $LASTEXITCODE -ne 0 }) }
    Check 'the PATH has it once' { Get-Content -Raw install.ps1 | Invoke-Expression; @(([Environment]::GetEnvironmentVariable('Path', 'User') -split ';') -eq "$root\bin").Count -eq 1 }
    Check 'on' { & $bank on | Out-Null; "a`nb`nc" | & "$root\old-names\tac.exe" | Select-Object -First 1 | ForEach-Object { $_ -match 'c' } }
    Check 'sort is left to PowerShell' { -not (Test-Path "$root\old-names\sort.exe") }
    Check 'unknown names are refused' { $ErrorActionPreference = 'Continue'; & $bank on nonsense 2>$null | Out-Null; $LASTEXITCODE -ne 0 }
    Check 'off for one' { & $bank off head | Out-Null; -not (Test-Path "$root\old-names\head.exe") -and (Test-Path "$root\old-names\tail.exe") }
    Check 'update keeps the names' { & $bank update | Out-Null; -not (Test-Path "$root\old-names\head.exe") -and (Test-Path "$root\old-names\tail.exe") }
    Check 'uninstall' { & $bank uninstall | Out-Null; foreach ($i in 1..50) { if (-not (Test-Path $root)) { break }; Start-Sleep -Milliseconds 200 }; -not (Test-Path $root) }
    Check 'the PATH is as before' { $now = [string]$key.GetValue('Path', '', 'DoNotExpandEnvironmentNames'); ($now -split ';' | Where-Object { $_ }) -join ';' -eq (($before -split ';' | Where-Object { $_ }) -join ';') }
} finally {
    if ($null -ne $kind) { $key.SetValue('Path', $before, $kind) } else { $key.DeleteValue('Path', $false) }
    Stop-Process -Id $server.Id
    Remove-Item -Recurse -Force $env:LOCALAPPDATA
    $env:LOCALAPPDATA = $real
}
exit $failed
