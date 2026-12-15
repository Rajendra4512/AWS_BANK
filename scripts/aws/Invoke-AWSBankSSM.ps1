[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)] [string[]] $Commands,
    [string] $Region = 'ap-southeast-2',
    [string] $InstanceId = 'i-045564fc5ba01cfb2',
    [string] $ExpectedAccountId = '213473482400',
    [string] $DocumentName = 'AWS-RunShellScript',
    [ValidateRange(1, 3600)] [int] $TimeoutSeconds = 300,
    [ValidateRange(1, 60)] [int] $PollIntervalSeconds = 5,
    [string] $AwsCliPath = 'aws'
)

$ErrorActionPreference = 'Stop'

function Redact-Output([string] $Text) {
    if ([string]::IsNullOrEmpty($Text)) { return $Text }
    return ($Text -replace '(?i)(aws_secret_access_key|aws_access_key_id|aws_session_token|authorization|password|token)\s*[:=]\s*[^\s,;]+', '$1=<redacted>')
}

function Invoke-AwsCli([string[]] $Arguments) {
    $stdoutPath = Join-Path ([IO.Path]::GetTempPath()) ('aws-bank-stdout-' + [guid]::NewGuid().ToString('N') + '.tmp')
    $stderrPath = Join-Path ([IO.Path]::GetTempPath()) ('aws-bank-stderr-' + [guid]::NewGuid().ToString('N') + '.tmp')
    try {
        & $AwsCliPath @Arguments 1> $stdoutPath 2> $stderrPath
        $exitCode = $LASTEXITCODE
        [pscustomobject]@{
            ExitCode = $exitCode
            StdOut = if (Test-Path -LiteralPath $stdoutPath) { Redact-Output (Get-Content -Raw -LiteralPath $stdoutPath) } else { '' }
            StdErr = if (Test-Path -LiteralPath $stderrPath) { Redact-Output (Get-Content -Raw -LiteralPath $stderrPath) } else { '' }
        }
    }
    finally { Remove-Item -LiteralPath $stdoutPath, $stderrPath -Force -ErrorAction SilentlyContinue }
}

function Write-Utf8NoBom([string] $Path, [string] $Content) {
    [IO.File]::WriteAllText($Path, $Content, (New-Object System.Text.UTF8Encoding($false)))
}

function New-SsmParameterFile([string[]] $SsmCommands) {
    $path = Join-Path ([IO.Path]::GetTempPath()) ('aws-bank-ssm-' + [guid]::NewGuid().ToString('N') + '.json')
    Write-Utf8NoBom -Path $path -Content ((@{ commands = @($SsmCommands) } | ConvertTo-Json -Depth 5 -Compress))
    return $path
}

function Test-CommandId([string] $CommandId) {
    return -not [string]::IsNullOrWhiteSpace($CommandId) -and $CommandId.Trim() -match '^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[1-5][0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}$'
}

function Invoke-AWSBankSSM {
    $result = [ordered]@{
        Success = $false; Region = $Region; InstanceId = $InstanceId; ExpectedAccountId = $ExpectedAccountId; DocumentName = $DocumentName
        CommandId = $null; SsmStatus = $null; ResponseCode = $null; StdOut = ''; StdErr = ''
        AccountId = $null; Error = $null
    }
    $parameterPath = $null
    try {
        if (-not (Get-Command $AwsCliPath -ErrorAction SilentlyContinue)) { throw "AWS CLI not found: $AwsCliPath" }
        $identity = Invoke-AwsCli -Arguments @('sts','get-caller-identity','--region',$Region,'--output','json')
        if ($identity.ExitCode -ne 0) { throw "AWS identity check failed: $($identity.StdErr.Trim())" }
        $result.AccountId = [string](($identity.StdOut | ConvertFrom-Json).Account)
        if ($result.AccountId -ne $ExpectedAccountId) { throw "AWS account mismatch: expected $ExpectedAccountId but received $($result.AccountId)" }

        $instance = Invoke-AwsCli -Arguments @('ec2','describe-instances','--region',$Region,'--instance-ids',$InstanceId,'--output','json')
        if ($instance.ExitCode -ne 0) { throw "EC2 instance check failed: $($instance.StdErr.Trim())" }
        $instanceJson = $instance.StdOut | ConvertFrom-Json
        if (-not $instanceJson.Reservations[0].Instances[0]) { throw "Target instance was not found: $InstanceId" }
        $instanceState = [string]$instanceJson.Reservations[0].Instances[0].State.Name
        $result.InstanceState = $instanceState
        if ($instanceState -ne 'running') { throw "Target instance is not running: $instanceState" }

        $ssmInfo = Invoke-AwsCli -Arguments @('ssm','describe-instance-information','--region',$Region,'--filters',"Key=InstanceIds,Values=$InstanceId",'--output','json')
        if ($ssmInfo.ExitCode -ne 0) { throw "SSM connectivity check failed: $($ssmInfo.StdErr.Trim())" }
        $ssmInfoJson = $ssmInfo.StdOut | ConvertFrom-Json
        if (-not $ssmInfoJson.InstanceInformationList -or $ssmInfoJson.InstanceInformationList[0].PingStatus -ne 'Online') { throw "SSM instance is not online: $InstanceId" }

        $parameterPath = New-SsmParameterFile -SsmCommands $Commands
        $send = Invoke-AwsCli -Arguments @('ssm','send-command','--region',$Region,'--document-name',$DocumentName,'--instance-ids',$InstanceId,'--parameters',('file://' + $parameterPath),'--timeout-seconds',$TimeoutSeconds,'--output','json')
        if ($send.ExitCode -ne 0) { throw "SSM send-command failed: $($send.StdErr.Trim())" }
        $commandId = [string](($send.StdOut | ConvertFrom-Json).Command.CommandId)
        if (-not (Test-CommandId $commandId)) { throw 'SSM returned an invalid or empty command ID' }
        $result.CommandId = $commandId

        $deadline = [DateTime]::UtcNow.AddSeconds($TimeoutSeconds)
        do {
            $invocation = Invoke-AwsCli -Arguments @('ssm','get-command-invocation','--region',$Region,'--command-id',$commandId,'--instance-id',$InstanceId,'--output','json')
            if ($invocation.ExitCode -ne 0) {
                $invocationError = [string]::Concat([string]$invocation.StdErr, "`n", [string]$invocation.StdOut)
                if ($invocationError.IndexOf('InvocationDoesNotExist', [StringComparison]::OrdinalIgnoreCase) -ge 0) {
                    if ([DateTime]::UtcNow -ge $deadline) { throw "SSM command timed out after $TimeoutSeconds seconds while waiting for invocation visibility" }
                    Start-Sleep -Seconds $PollIntervalSeconds
                    continue
                }
                throw "SSM invocation lookup failed: $($invocation.StdErr.Trim())"
            }
            $invocationJson = $invocation.StdOut | ConvertFrom-Json
            $result.SsmStatus = [string]$invocationJson.Status
            $result.ResponseCode = $invocationJson.ResponseCode
            $result.StdOut = Redact-Output ([string]$invocationJson.StandardOutputContent)
            $result.StdErr = Redact-Output ([string]$invocationJson.StandardErrorContent)
            if ($result.SsmStatus -notin @('Pending','InProgress','Delayed','Queued')) { break }
            if ([DateTime]::UtcNow -ge $deadline) { throw "SSM command timed out after $TimeoutSeconds seconds" }
            Start-Sleep -Seconds $PollIntervalSeconds
        } while ($true)

        $result.Success = ($result.SsmStatus -eq 'Success' -and [int]$result.ResponseCode -eq 0)
        if (-not $result.Success) { $result.Error = "SSM status '$($result.SsmStatus)' or response code '$($result.ResponseCode)' indicates failure" }
    }
    catch { $result.Error = Redact-Output $_.Exception.Message }
    finally { if ($parameterPath) { Remove-Item -LiteralPath $parameterPath -Force -ErrorAction SilentlyContinue } }
    return [pscustomobject]$result
}

$execution = Invoke-AWSBankSSM
$execution | ConvertTo-Json -Depth 8
if (-not $execution.Success) { exit 1 }
