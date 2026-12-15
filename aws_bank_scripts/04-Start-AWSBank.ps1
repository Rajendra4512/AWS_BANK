#Requires -Version 5.1
[CmdletBinding()]
param(
    [string]$Region = 'ap-southeast-2',
    [string]$AccountId = '213473482400',
    [string]$InstanceId = 'i-045564fc5ba01cfb2',
    [switch]$ConfirmStart,
    [switch]$OpenPortForward
)
$ErrorActionPreference = 'Stop'
if (-not (Get-Command aws -ErrorAction SilentlyContinue)) { throw 'AWS CLI not found.' }
$actual = (& aws sts get-caller-identity --query Account --output text).Trim()
if ($LASTEXITCODE -ne 0 -or $actual -ne $AccountId) { throw "Account mismatch; expected $AccountId, got $actual" }
$state = (& aws ec2 describe-instances --instance-ids $InstanceId --region $Region --query 'Reservations[0].Instances[0].State.Name' --output text).Trim()
if ($LASTEXITCODE -ne 0) { throw 'Cannot read EC2 state.' }
Write-Host "EC2 $InstanceId is currently $state"
if ($state -eq 'stopped') {
    if (-not $ConfirmStart) { Write-Host 'DRY RUN: Rerun with -ConfirmStart to start EC2 (compute charges resume).' -ForegroundColor Yellow; exit 0 }
    & aws ec2 start-instances --instance-ids $InstanceId --region $Region --output table
    if ($LASTEXITCODE -ne 0) { throw 'EC2 start request failed.' }
} elseif ($state -notin @('running','pending')) { throw "Unexpected EC2 state '$state'. No changes made." }
Write-Host 'Waiting for EC2 running and status checks...'
& aws ec2 wait instance-running --instance-ids $InstanceId --region $Region
if ($LASTEXITCODE -ne 0) { throw 'Instance did not reach running state in time.' }
& aws ec2 wait instance-status-ok --instance-ids $InstanceId --region $Region
if ($LASTEXITCODE -ne 0) { Write-Warning 'EC2 status checks not yet OK; inspect instance status before accessing app.'; exit 1 }
Write-Host 'EC2 status checks passed. Docker app readiness has NOT been verified.' -ForegroundColor Green
Write-Host 'SSM port forward uses localhost:17005 (not 7005, which Docker Desktop owns).'
Write-Host 'URL after SSM connection: http://127.0.0.1:17005/'
if ($OpenPortForward) {
    Write-Host 'Starting SSM port forwarding in this terminal. Keep it open; Ctrl+C closes the tunnel.'
    & aws ssm start-session --target $InstanceId --document-name AWS-StartPortForwardingSession --parameters 'portNumber=7005,localPortNumber=17005' --region $Region
    if ($LASTEXITCODE -ne 0) { throw 'SSM forwarding failed. Check SSM agent, IAM and local port 17005.' }
} else {
    Write-Host 'To open tunnel: .\04-Start-AWSBank.ps1 -OpenPortForward'
}
