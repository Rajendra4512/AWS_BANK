#Requires -Version 5.1
[CmdletBinding()]
param(
    [string]$Region = 'ap-southeast-2',
    [string]$AccountId = '213473482400',
    [string]$InstanceId = 'i-045564fc5ba01cfb2',
    [switch]$ConfirmStop
)
$ErrorActionPreference = 'Stop'
if (-not (Get-Command aws -ErrorAction SilentlyContinue)) { throw 'AWS CLI not found.' }
$actual = (& aws sts get-caller-identity --query Account --output text).Trim()
if ($LASTEXITCODE -ne 0 -or $actual -ne $AccountId) { throw "Account mismatch; expected $AccountId, got $actual" }
$state = (& aws ec2 describe-instances --instance-ids $InstanceId --region $Region --query 'Reservations[0].Instances[0].State.Name' --output text).Trim()
if ($LASTEXITCODE -ne 0) { throw 'Cannot read EC2 state.' }
Write-Host "EC2 $InstanceId is currently $state"
if ($state -eq 'stopped') { Write-Host 'Already stopped; nothing to do.' -ForegroundColor Green; exit 0 }
if ($state -eq 'stopping') { Write-Host 'Already stopping; nothing to do.'; exit 0 }
if ($state -ne 'running') { throw "Unexpected EC2 state '$state'. No changes made." }
if (-not $ConfirmStop) { Write-Host 'DRY RUN: To stop this specific instance, rerun with -ConfirmStop.' -ForegroundColor Yellow; exit 0 }
Write-Host 'WARNING: This stops the whole EC2 instance and all Docker processes on it.' -ForegroundColor Yellow
Write-Host 'EBS, ECR, S3, CloudWatch, and other separately billed AWS resources remain intact and may incur charges.'
& aws ec2 stop-instances --instance-ids $InstanceId --region $Region --output table
if ($LASTEXITCODE -ne 0) { throw 'EC2 stop request failed.' }
& aws ec2 wait instance-stopped --instance-ids $InstanceId --region $Region
if ($LASTEXITCODE -ne 0) { throw 'Stop requested, but wait timed out; check EC2 state.' }
Write-Host 'EC2 stopped successfully. Data volumes were not deleted.' -ForegroundColor Green
