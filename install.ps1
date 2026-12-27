# Installs or updates blood-bank for the current user on Windows. No administrator rights needed.
#   irm https://arxhr007.github.io/blood-bank/install.ps1 | iex
# $env:BLOOD_BANK_VERSION = 'v0.4.0' picks a release.
& {
    $ErrorActionPreference = 'Stop'
    $ProgressPreference = 'SilentlyContinue'
    if ($env:PROCESSOR_ARCHITECTURE -ne 'AMD64' -and $env:PROCESSOR_ARCHITEW6432 -ne 'AMD64') { throw 'blood-bank: there are only files for 64-bit x86 Windows.' }
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

    $repo = 'https://github.com/arxhr007/blood-bank/releases'
    $from = if ($env:BLOOD_BANK_FROM) { $env:BLOOD_BANK_FROM } elseif ($env:BLOOD_BANK_VERSION) { "$repo/download/$env:BLOOD_BANK_VERSION" } else { "$repo/latest/download" }
    $file = 'blood-bank-windows-x86_64.zip'
    $root = Join-Path $env:LOCALAPPDATA 'blood-bank'
    $tmp = Join-Path $env:LOCALAPPDATA ('.blood-bank.' + [Guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory $tmp | Out-Null
    try {
        Write-Host "Downloading $file"
        Invoke-WebRequest -UseBasicParsing "$from/$file" -OutFile "$tmp\$file"
        Invoke-WebRequest -UseBasicParsing "$from/SHA256SUMS.txt" -OutFile "$tmp\sums"
        $want = Get-Content "$tmp\sums" | Where-Object { $_ -match "^([0-9a-f]{64})\s+\*?$([regex]::Escape($file))$" } | ForEach-Object { $_.Substring(0, 64) }
        if (-not $want -or $want -ne (Get-FileHash "$tmp\$file" -Algorithm SHA256).Hash) { throw 'blood-bank: the download is damaged: its checksum does not match. Nothing was changed.' }
        Expand-Archive "$tmp\$file" "$tmp\out"
        $new = (Get-ChildItem "$tmp\out" -Directory | Select-Object -First 1).FullName
        & "$new\bin\bhead.exe" --version | Out-Null
        if ($LASTEXITCODE -ne 0) { throw 'blood-bank: the tools do not start on this computer. Nothing was changed.' }

        $names = @()
        if (Test-Path $root) {
            if (-not (Test-Path "$root\VERSION")) { throw "blood-bank: $root exists but was not made by this installer." }
            $names = @(Get-ChildItem "$root\old-names" -Filter *.exe -ErrorAction SilentlyContinue | ForEach-Object { $_.BaseName })
            try { Move-Item $root "$tmp\old" } catch { throw 'blood-bank: a tool is still running. Close it and try again. Nothing was changed.' }
        }
        try { Move-Item $new $root } catch { if (Test-Path "$tmp\old") { Move-Item "$tmp\old" $root }; throw }
        New-Item -ItemType Directory -Force "$root\old-names" | Out-Null
        if ($names) { & "$root\bin\blood-bank.cmd" on @names | Out-Null }

        # Kept as it is stored, so that entries such as %USERPROFILE%\bin stay that way.
        $key = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey('Environment', $true)
        $path = [string]$key.GetValue('Path', '', 'DoNotExpandEnvironmentNames')
        $parts = @($path -split ';' | Where-Object { $_ })
        $add = @("$root\bin", "$root\old-names") | Where-Object { $parts -notcontains $_ }
        if ($add) {
            $key.SetValue('Path', (($parts + $add) -join ';'), 'ExpandString')
            # Setting any variable this way tells other programs that the environment changed.
            [Environment]::SetEnvironmentVariable('BLOOD_BANK_TOLD', '1', 'User')
            [Environment]::SetEnvironmentVariable('BLOOD_BANK_TOLD', $null, 'User')
            $env:Path = $env:Path.TrimEnd(';') + ';' + ($add -join ';')
            Write-Host 'Added the tools to your PATH'
        }
        $key.Close()
        Write-Host "Installed $(Get-Content "$root\VERSION") to $root"
        Write-Host 'Try: bhead --help'
        Write-Host 'To use Linux names such as head, awk and sed: blood-bank on'
    } finally { Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue }
}
