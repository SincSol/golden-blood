# Observe only the two probe processes started here. Never capture user process data.
$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

function Start-BurstProbe([string] $Executable) {
    $start = [System.Diagnostics.ProcessStartInfo]::new($Executable)
    $start.UseShellExecute = $false
    $start.RedirectStandardInput = $true
    $start.RedirectStandardOutput = $true
    return [System.Diagnostics.Process]::Start($start)
}

function Assert-BurstMarker($Child, [string] $Marker) {
    $read = $Child.StandardOutput.ReadLineAsync()
    if (-not $read.Wait(30000) -or $read.Result -ne $Marker) {
        throw "Missing worker marker $Marker"
    }
}

function Send-BurstByte($Child) {
    $Child.StandardInput.BaseStream.WriteByte(120)
    $Child.StandardInput.BaseStream.Flush()
}

function Get-BurstSnapshot($Child) {
    $Child.Refresh()
    if ($Child.HasExited) { throw "Probe exited during observation" }
    return @{
        threads = @($Child.Threads | ForEach-Object { $_.Id })
        rss = $Child.WorkingSet64
        cpu100ns = $Child.TotalProcessorTime.Ticks
    }
}

$work = Join-Path ([IO.Path]::GetTempPath()) ([Guid]::NewGuid().ToString())
$null = New-Item -ItemType Directory -Path $work
$children = @{}
try {
    $before = @{}
    $settled = @{}
    foreach ($name in "bare", "burst") {
        $out = Join-Path $work $name
        blood build --dev --frozen "${name}_probe.main" -o $out
        if ($LASTEXITCODE -ne 0) { throw "Build failed for $name" }
        $children[$name] = Start-BurstProbe "$out.exe"
        Assert-BurstMarker $children[$name] "ready"
        $before[$name] = Get-BurstSnapshot $children[$name]
    }
    foreach ($child in $children.Values) { Send-BurstByte $child }
    foreach ($child in $children.Values) { Assert-BurstMarker $child "joined" }
    Start-Sleep -Seconds 8
    foreach ($name in $children.Keys) { $settled[$name] = Get-BurstSnapshot $children[$name] }
    $clock = [Diagnostics.Stopwatch]::StartNew()
    Start-Sleep -Seconds 5
    $elapsed = $clock.ElapsedMilliseconds
    foreach ($name in "bare", "burst") {
        $end = Get-BurstSnapshot $children[$name]
        $old = $before[$name].threads
        $extra = @($settled[$name].threads + $end.threads | Where-Object { $_ -notin $old })
        [ordered]@{
            lane = $name
            before = $old.Count
            settled = $settled[$name].threads.Count
            final = $end.threads.Count
            rss = $end.rss
            cpu100ns = $end.cpu100ns - $settled[$name].cpu100ns
            elapsed_ms = $elapsed
        } | ConvertTo-Json -Compress
        if ($extra.Count -gt 0) { throw "Unexpected surviving thread in $name" }
        $child = $children[$name]
        Send-BurstByte $child
        if (-not $child.WaitForExit(10000) -or $child.ExitCode -ne 0) {
            throw "Workload or retained capacity failed for $name"
        }
    }
} finally {
    foreach ($child in $children.Values) {
        if (-not $child.HasExited) { $child.Kill(); $child.WaitForExit() }
        $child.Dispose()
    }
    Remove-Item -LiteralPath $work -Recurse -Force
}
