$ErrorActionPreference = 'Stop'
$root = Join-Path ([IO.Path]::GetTempPath()) ('aws-bank-admin-http-' + [guid]::NewGuid().ToString('N'))
$data = Join-Path $root 'data'
$artifacts = Join-Path $root 'artifacts'
New-Item -ItemType Directory -Path $data, $artifacts | Out-Null
$adminPassword = [guid]::NewGuid().ToString('N') + 'Aa1!'
$resetPassword = [guid]::NewGuid().ToString('N') + 'Bb2!'
$userPassword = [guid]::NewGuid().ToString('N') + 'Cc3!'
$env:AWS_BANK_DATA_DIR = $data
$env:AWS_BANK_ARTIFACT_DIR = $artifacts
$env:AWS_BANK_BOOTSTRAP_PASSWORD = $adminPassword
$env:AWS_BANK_SESSION_SECRET = [guid]::NewGuid().ToString('N')
$server = $null
$serverStdout = Join-Path $root 'server.stdout.log'
$serverStderr = Join-Path $root 'server.stderr.log'

function Invoke-ExpectedFailure([scriptblock] $Action, [int] $StatusCode, [string] $Name) {
    try { & $Action | Out-Null; throw "$Name unexpectedly succeeded" }
    catch {
        if (-not $_.Exception.Response -or $_.Exception.Response.StatusCode.value__ -ne $StatusCode) { throw }
        Write-Output "PASS $Name"
    }
}

try {
    $server = Start-Process -FilePath (Join-Path (Get-Location) '.venv\Scripts\python.exe') -ArgumentList @('-m','uvicorn','app.main:app','--app-dir',(Get-Location).Path,'--host','127.0.0.1','--port','7005','--log-level','error') -WorkingDirectory $root -RedirectStandardOutput $serverStdout -RedirectStandardError $serverStderr -WindowStyle Hidden -PassThru
    $ready = $false
    for ($i = 0; $i -lt 20; $i++) {
        Start-Sleep -Milliseconds 250
        try { if ((Invoke-RestMethod 'http://127.0.0.1:7005/api/health').status -eq 'ok') { $ready = $true; break } } catch {}
    }
    if (-not $ready) { throw "local app did not become ready: $(Get-Content -Raw $serverStderr -ErrorAction SilentlyContinue)" }

    $session = New-Object Microsoft.PowerShell.Commands.WebRequestSession
    Invoke-ExpectedFailure { Invoke-WebRequest 'http://127.0.0.1:7005/api/login' -Method Post -WebSession $session -ContentType 'application/json' -Body (@{ username = 'admin'; password = 'wrong' } | ConvertTo-Json) } 401 'invalid admin login rejected'

    $login = Invoke-RestMethod 'http://127.0.0.1:7005/api/login' -Method Post -WebSession $session -ContentType 'application/json' -Body (@{ username = 'admin'; password = $adminPassword } | ConvertTo-Json)
    if ($login.role -ne 'admin') { throw 'admin login did not return admin role' }
    if ((Invoke-WebRequest 'http://127.0.0.1:7005/api/admin/users' -WebSession $session).StatusCode -ne 200) { throw 'admin-only endpoint unavailable' }
    Write-Output 'PASS valid admin login and admin-only access'

    if ((Invoke-WebRequest 'http://127.0.0.1:7005/api/admin/users/admin/password' -Method Put -WebSession $session -ContentType 'application/json' -Body (@{ password = $resetPassword } | ConvertTo-Json)).StatusCode -ne 200) { throw 'admin password reset failed' }
    $session2 = New-Object Microsoft.PowerShell.Commands.WebRequestSession
    Invoke-ExpectedFailure { Invoke-WebRequest 'http://127.0.0.1:7005/api/login' -Method Post -WebSession $session2 -ContentType 'application/json' -Body (@{ username = 'admin'; password = $adminPassword } | ConvertTo-Json) } 401 'old admin password rejected after reset'
    $resetLogin = Invoke-RestMethod 'http://127.0.0.1:7005/api/login' -Method Post -WebSession $session2 -ContentType 'application/json' -Body (@{ username = 'admin'; password = $resetPassword } | ConvertTo-Json)
    if ($resetLogin.role -ne 'admin') { throw 'reset admin password did not authenticate' }
    Write-Output 'PASS reset admin password authenticated'

    Invoke-WebRequest 'http://127.0.0.1:7005/api/admin/users' -Method Post -WebSession $session2 -ContentType 'application/json' -Body (@{ username = 'regular-test-user'; password = $userPassword; role = 'user' } | ConvertTo-Json) | Out-Null
    $session3 = New-Object Microsoft.PowerShell.Commands.WebRequestSession
    $userLogin = Invoke-RestMethod 'http://127.0.0.1:7005/api/login' -Method Post -WebSession $session3 -ContentType 'application/json' -Body (@{ username = 'regular-test-user'; password = $userPassword } | ConvertTo-Json)
    if ($userLogin.role -ne 'user') { throw 'regular user role mismatch' }
    Invoke-ExpectedFailure { Invoke-WebRequest 'http://127.0.0.1:7005/api/admin/users' -WebSession $session3 } 403 'regular user denied admin-only access'
}
finally {
    if ($server) { Stop-Process -Id $server.Id -Force -ErrorAction SilentlyContinue }
    Remove-Item Env:AWS_BANK_DATA_DIR, Env:AWS_BANK_ARTIFACT_DIR, Env:AWS_BANK_BOOTSTRAP_PASSWORD, Env:AWS_BANK_SESSION_SECRET -ErrorAction SilentlyContinue
    Remove-Item -LiteralPath $root -Recurse -Force -ErrorAction SilentlyContinue
}
