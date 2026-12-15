$ErrorActionPreference = 'Stop'
$scriptPath = Join-Path $PSScriptRoot '..\scripts\aws\Invoke-AWSBankSSM.ps1'
$tempRoot = Join-Path ([IO.Path]::GetTempPath()) ('aws-bank-ssm-targeted-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $tempRoot | Out-Null
$fakeAws = Join-Path $tempRoot 'fakeaws.cmd'
$fakeImplementation = Join-Path $tempRoot 'fakeaws.ps1'
$calls = Join-Path $tempRoot 'calls.log'
$delayMarker = Join-Path $tempRoot 'delay.marker'
$fake = "@echo off`r`npowershell -NoProfile -ExecutionPolicy Bypass -File `"$fakeImplementation`" %*`r`nexit /b %ERRORLEVEL%`r`n"
$fakeImplementationText = @'
param([Parameter(ValueFromRemainingArguments = $true)][string[]] $Arguments)
Add-Content -LiteralPath $env:AWS_BANK_TEST_CALLS -Value ($Arguments -join ' ')
$action = if ($Arguments.Count -gt 0) { $Arguments[0] } else { '' }
$subaction = if ($Arguments.Count -gt 1) { $Arguments[1] } else { '' }
if ($action -eq 'sts') {
    if ($env:AWS_BANK_TEST_MODE -eq 'account-mismatch') { '{"Account":"999999999999"}' } else { '{"Account":"213473482400"}' }
    exit 0
}
if ($action -eq 'ec2') {
    if ($env:AWS_BANK_TEST_MODE -eq 'stopped') { '{"Reservations":[{"Instances":[{"State":{"Name":"stopped"}}]}]}' } else { '{"Reservations":[{"Instances":[{"State":{"Name":"running"}}]}]}' }
    exit 0
}
if ($action -eq 'ssm' -and $subaction -eq 'describe-instance-information') { '{"InstanceInformationList":[{"PingStatus":"Online"}]}' ; exit 0 }
if ($action -eq 'ssm' -and $subaction -eq 'send-command') { '{"Command":{"CommandId":"123e4567-e89b-12d3-a456-426614174000"}}' ; exit 0 }
if ($action -eq 'ssm' -and $subaction -eq 'get-command-invocation') {
    if ($env:AWS_BANK_TEST_MODE -eq 'invocation-delay' -and -not (Test-Path -LiteralPath $env:AWS_BANK_DELAY_MARKER)) {
        Set-Content -LiteralPath $env:AWS_BANK_DELAY_MARKER -Value 'seen'
        Write-Output 'InvocationDoesNotExist'
        exit 254
    }
    '{"Status":"Success","ResponseCode":0,"StandardOutputContent":"ok","StandardErrorContent":""}'
    exit 0
}
exit 1
'@
Set-Content -LiteralPath $fakeAws -Value $fake -Encoding ascii
Set-Content -LiteralPath $fakeImplementation -Value $fakeImplementationText -Encoding utf8
 $env:AWS_BANK_TEST_CALLS = $calls
try {
    $env:AWS_BANK_TEST_MODE = 'account-mismatch'
    Remove-Item -LiteralPath $calls -Force -ErrorAction SilentlyContinue
    & $scriptPath -Commands @('echo test') -AwsCliPath $fakeAws -TimeoutSeconds 3 -PollIntervalSeconds 1 | Out-Null
    if ($LASTEXITCODE -eq 0) { throw 'account mismatch was accepted' }
    if ((Get-Content -Raw -LiteralPath $calls) -match 'send-command') { throw 'SSM submission occurred after account mismatch' }
    Write-Output 'PASS account mismatch rejected before SSM submission'

    $env:AWS_BANK_TEST_MODE = 'stopped'
    Remove-Item -LiteralPath $calls -Force -ErrorAction SilentlyContinue
    & $scriptPath -Commands @('echo test') -AwsCliPath $fakeAws -TimeoutSeconds 3 -PollIntervalSeconds 1 | Out-Null
    if ($LASTEXITCODE -eq 0) { throw 'stopped instance was accepted' }
    if ((Get-Content -Raw -LiteralPath $calls) -match 'send-command') { throw 'SSM submission occurred for stopped instance' }
    Write-Output 'PASS stopped instance rejected before SSM submission'

    $env:AWS_BANK_TEST_MODE = 'invocation-delay'
    $env:AWS_BANK_DELAY_MARKER = $delayMarker
    Set-Content -LiteralPath $calls -Value ''
    & $scriptPath -Commands @('echo test') -AwsCliPath $fakeAws -TimeoutSeconds 5 -PollIntervalSeconds 1 | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'InvocationDoesNotExist retry did not recover' }
    $callLines = @(Get-Content -LiteralPath $calls | Where-Object { $_ -and $_.Trim() })
    $expectedPrefixes = @(
        'sts get-caller-identity --region ap-southeast-2 --output json',
        'ec2 describe-instances --region ap-southeast-2 --instance-ids i-045564fc5ba01cfb2 --output json',
        'ssm describe-instance-information --region ap-southeast-2 --filters Key=InstanceIds,Values=i-045564fc5ba01cfb2 --output json',
        'ssm send-command --region ap-southeast-2 --document-name AWS-RunShellScript --instance-ids i-045564fc5ba01cfb2',
        'ssm get-command-invocation --region ap-southeast-2 --command-id 123e4567-e89b-12d3-a456-426614174000 --instance-id i-045564fc5ba01cfb2 --output json'
    )
    if ($callLines.Count -lt $expectedPrefixes.Count) { throw 'AWS CLI call trace is incomplete' }
    for ($i = 0; $i -lt $expectedPrefixes.Count; $i++) { if (-not $callLines[$i].StartsWith($expectedPrefixes[$i])) { throw "AWS CLI argument order mismatch at call $i" } }
    Write-Output 'PASS AWS CLI argument order for STS, EC2, SSM describe, send-command, and invocation'
    Write-Output 'PASS InvocationDoesNotExist retried until invocation became visible'
}
finally {
    Remove-Item Env:AWS_BANK_TEST_MODE, Env:AWS_BANK_DELAY_MARKER, Env:AWS_BANK_TEST_CALLS -ErrorAction SilentlyContinue
    Remove-Item -LiteralPath $tempRoot -Recurse -Force -ErrorAction SilentlyContinue
}
