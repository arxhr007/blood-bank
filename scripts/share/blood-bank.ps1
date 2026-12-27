# Manages an installed blood-bank: old names, updates, removal. Started by blood-bank.cmd.
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$old = Join-Path $root 'old-names'
$known = Get-Content (Join-Path $root 'names') | ForEach-Object { $t, $n, $w = $_ -split ' '; [pscustomobject]@{ Tool = $t; Name = $n; When = $w } }
$command, $names = $args
function Exit-With($text) { [Console]::Error.WriteLine("blood-bank: $text"); exit 1 }
function Find-Name($n) {
    $k = $known | Where-Object { $_.Tool -eq $n -or $_.Name -eq $n } | Select-Object -First 1
    if (-not $k) { Exit-With "no tool stands in for $n here (see blood-bank list)" }
    $k
}
switch ($command) {
    'list' {
        foreach ($t in Get-ChildItem "$root\bin" -Filter *.exe) {
            $k = $known | Where-Object Tool -eq $t.BaseName
            if (-not $k) { $t.BaseName }
            elseif (Test-Path "$old\$($k.Name).exe") { '{0,-12} {1} runs this' -f $k.Tool, $k.Name }
            else { '{0,-12} can stand in for {1}' -f $k.Tool, $k.Name }
        }
    }
    'on' {
        $pick = if ($names) { $names | ForEach-Object { Find-Name $_ } } else { $known | Where-Object When -eq 'on' }
        # A second name for the same file, so it takes no extra room.
        foreach ($k in $pick) { if (-not (Test-Path "$old\$($k.Name).exe")) { New-Item -ItemType HardLink "$old\$($k.Name).exe" -Target "$root\bin\$($k.Tool).exe" | Out-Null } }
        "Turned on: $($pick.Name -join ' ')"
        $left = $known | Where-Object { -not (Test-Path "$old\$($_.Name).exe") }
        if ($left -and -not $names) { "Turn on by name if you want them: $($left.Name -join ' ')" }
        'Commands already on your PATH under these names keep working as before: they come first.'
    }
    'off' {
        $pick = if ($names) { $names | ForEach-Object { Find-Name $_ } } else { $known }
        foreach ($k in $pick) { Remove-Item "$old\$($k.Name).exe" -ErrorAction SilentlyContinue }
        'Done.'
    }
    'update' {
        $from = if ($env:BLOOD_BANK_FROM) { $env:BLOOD_BANK_FROM } else { 'https://github.com/arxhr007/blood-bank/releases/latest/download' }
        [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
        # In a process of its own: this script is inside the folder being replaced.
        $me = "$env:TEMP\blood-bank-install.ps1"
        Invoke-WebRequest -UseBasicParsing "$from/install.ps1" -OutFile $me
        Set-Location $env:TEMP
        & powershell -NoProfile -ExecutionPolicy Bypass -File $me
        Remove-Item $me
    }
    'uninstall' {
        if (-not (Test-Path "$root\VERSION") -or (Split-Path $root -Leaf) -ne 'blood-bank') { Exit-With "$root does not look like an installation; not removing it" }
        $key = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey('Environment', $true)
        $path = [string]$key.GetValue('Path', '', 'DoNotExpandEnvironmentNames')
        # The same folder can be written in more than one way, such as with a short name (USERNA~1).
        function Get-Long($p) { try { [IO.Path]::GetFullPath([Environment]::ExpandEnvironmentVariables($p)).TrimEnd('\') } catch { $p } }
        $mine = (Get-Long "$root\bin"), (Get-Long $old)
        $key.SetValue('Path', (($path -split ';' | Where-Object { $_ -and $mine -notcontains (Get-Long $_) }) -join ';'), 'ExpandString')
        $key.Close()
        Set-Location $env:TEMP
        # Windows complains when the .cmd file that started this goes away, so that one goes a moment later.
        $last = "$root\bin\blood-bank.cmd"
        Get-ChildItem $root -Recurse -File | Where-Object FullName -ne $last | Remove-Item -Force
        Get-ChildItem $root -Directory | Where-Object Name -ne 'bin' | Remove-Item -Recurse -Force
        Start-Process cmd -WindowStyle Hidden -ArgumentList "/c ping -n 3 127.0.0.1 > nul & del `"$last`" & rmdir `"$root\bin`" & rmdir `"$root`""
        "Removed $root"
    }
    { $_ -in '-V', '--version' } { Get-Content "$root\VERSION" }
    default {
        @'
Usage: blood-bank COMMAND

  list            show the tools and which Linux names are on
  on [NAME...]    use tools under their Linux names, such as head, awk and sed
  off [NAME...]   stop using those names
  update          install the latest release
  uninstall       remove everything

ls, cp, sort and other names that PowerShell already uses are left alone.
'@
        if ($command -and $command -notin 'help', '-h', '--help') { exit 2 }
    }
}
