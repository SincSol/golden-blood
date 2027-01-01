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

function Get-NewBurstThreads($Before, $Settled, $Final) {
    @($Settled + $Final | Where-Object { $_ -notin $Before } | Sort-Object -Unique)
}

# A replacement can keep the count unchanged. Both snapshots matter.
if (@(Get-NewBurstThreads @(1,2) @(1,3) @(1,2)).Count -ne 1 -or
    @(Get-NewBurstThreads @(1,2) @(1,2) @(1,3)).Count -ne 1 -or
    @(Get-NewBurstThreads @(1,2) @(2,1) @(1)).Count -ne 0) {
    throw "Thread identity controls failed"
}

$work = Join-Path ([IO.Path]::GetTempPath()) ([Guid]::NewGuid().ToString())
$null = New-Item -ItemType Directory -Path $work
$children = @{}
try {
    $ready = @{}
    $before = @{}
    $settled = @{}
    foreach ($name in "bare", "burst") {
        $out = Join-Path $work $name
        blood build --dev --frozen "${name}_probe.main" -o $out
        if ($LASTEXITCODE -ne 0) { throw "Build failed for $name" }
    }
    foreach ($name in "bare", "burst") {
        $children[$name] = Start-BurstProbe (Join-Path $work "$name.exe")
        Assert-BurstMarker $children[$name] "ready"
        $ready[$name] = Get-BurstSnapshot $children[$name]
    }
    # Both probes block before admitting any work. Measure startup separately.
    Start-Sleep -Seconds 8
    foreach ($name in "bare", "burst") {
        $before[$name] = Get-BurstSnapshot $children[$name]
    }
    foreach ($child in $children.Values) { Send-BurstByte $child }
    foreach ($child in $children.Values) { Assert-BurstMarker $child "joined" }
    Start-Sleep -Seconds 8
    foreach ($name in $children.Keys) { $settled[$name] = Get-BurstSnapshot $children[$name] }
    $clock = [Diagnostics.Stopwatch]::StartNew()
    Start-Sleep -Seconds 5
    $elapsed = $clock.ElapsedMilliseconds
    $final = @{}
    foreach ($name in $children.Keys) { $final[$name] = Get-BurstSnapshot $children[$name] }
    $faults = @()
    foreach ($name in "bare", "burst") {
        $end = $final[$name]
        $old = $before[$name].threads
        $extra = @(Get-NewBurstThreads $old $settled[$name].threads $end.threads)
        $cpu = $end.cpu100ns - $settled[$name].cpu100ns
        [ordered]@{
            lane = $name
            ready = $ready[$name].threads.Count
            before = $old.Count
            new_after_work = $extra.Count
            settled = $settled[$name].threads.Count
            final = $end.threads.Count
            rss = $end.rss
            cpu100ns = $cpu
            elapsed_ms = $elapsed
        } | ConvertTo-Json -Compress
        if ($extra.Count -gt 0) { $faults += "Unexpected surviving thread in $name" }
        if ($cpu -ne 0) { $faults += "Idle CPU time changed in $name" }
    }
    foreach ($sample in $settled, $final) {
        if ($sample.burst.rss - $sample.bare.rss -gt 5000000) { $faults += "Excess working set" }
    }
    foreach ($name in "bare", "burst") {
        $child = $children[$name]
        Send-BurstByte $child
        if (-not $child.WaitForExit(10000) -or $child.ExitCode -ne 0) {
            throw "Workload or retained capacity failed for $name"
        }
    }
    if ($faults.Count) { throw ($faults -join ", ") }
} finally {
    foreach ($child in $children.Values) {
        if (-not $child.HasExited) { $child.Kill(); $child.WaitForExit() }
        $child.Dispose()
    }
    Remove-Item -LiteralPath $work -Recurse -Force
}
