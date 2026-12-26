# All tests, in four groups at once, then the speed test alone and the benchmark. Takes about a minute.
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot)
$env:PYTHONUTF8 = '1'
# a syntax error in one web file would make every browser test wait for its timeout
foreach ($f in Get-ChildItem svaraganit\static\js\*.js) { cmd /c "node --input-type=module --check < `"$($f.FullName)`""; if ($LASTEXITCODE) { throw "$($f.Name) has a syntax error." } }
$py = (Resolve-Path .venv\Scripts\python.exe).Path
& $py -m pip install -q -r requirements-dev.txt
if ($LASTEXITCODE) { throw 'The test packages could not be installed.' }
$groups = @('tests/unit tests/integration tests/test_svaraganit_v4.py tests/test_svaraganit_v5_refoundation.py', 'tests/frontend/test_app.py tests/frontend/test_offline.py', 'tests/frontend/test_accessibility.py tests/frontend/test_classroom.py', 'tests/frontend/test_genai_workflow.py')
$jobs = foreach ($g in $groups) { Start-Job { param($d, $p, $a) Set-Location $d; & $p -m pytest -q $a.Split(' ') | Select-Object -Last 25; "exit $LASTEXITCODE" } -ArgumentList (Get-Location).Path, $py, $g }
$out = $jobs | Wait-Job | Receive-Job
$out
$bad = $groups.Count - @($out | Where-Object { $_ -eq 'exit 0' }).Count  # a group that crashed counts as failed
& $py -m pytest -q -s tests/frontend/test_performance.py; if ($LASTEXITCODE) { $bad++ }
& $py scripts/svarabench.py; if ($LASTEXITCODE) { $bad++ }
if ($bad) { Write-Output "$bad group(s) FAILED"; exit 1 }
Write-Output 'All groups passed.'
