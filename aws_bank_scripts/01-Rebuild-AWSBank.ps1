#Requires -Version 5.1
[CmdletBinding()]
param(
    [string]$ProjectDir = 'C:\Users\raj45\OneDrive\Desktop\AWS_BANK_project\AWS_BANK_git_sync',
    [string]$Region = 'ap-southeast-2',
    [string]$AccountId = '213473482400',
    [string]$Repository = 'aws-bank',
    [string]$Dockerfile = 'Dockerfile',
    [string]$BuildContext = '.',
    [switch]$PushToECR
)
$ErrorActionPreference = 'Stop'
function Assert-LastExit([string]$Operation) { if ($LASTEXITCODE -ne 0) { throw "$Operation failed (exit code $LASTEXITCODE)." } }
if (-not (Test-Path -LiteralPath $ProjectDir -PathType Container)) { throw "Project directory not found: $ProjectDir" }
Set-Location -LiteralPath $ProjectDir
Write-Host "Working directory: $(Get-Location)"
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) { throw 'Docker CLI is not installed or not in PATH.' }
& docker info --format '{{.ServerVersion}}' | Out-Null; Assert-LastExit 'Docker daemon check'
if (-not (Test-Path -LiteralPath $Dockerfile -PathType Leaf)) {
    Write-Host 'Dockerfile was not found at the project root. Available Dockerfiles:' -ForegroundColor Yellow
    Get-ChildItem -Path . -Filter Dockerfile -Recurse -File -ErrorAction SilentlyContinue | Select-Object -First 12 -ExpandProperty FullName
    throw 'Supply -Dockerfile and -BuildContext explicitly; no build was started.'
}
if (-not (Test-Path -LiteralPath $BuildContext -PathType Container)) { throw "Build context not found: $BuildContext" }
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$tag = "build-$stamp"
$localImage = "aws-bank:$tag"
Write-Host "Building $localImage using Dockerfile=$Dockerfile and context=$BuildContext"
& docker build --file $Dockerfile --tag $localImage $BuildContext
Assert-LastExit 'Docker build'
Write-Host "Local image built: $localImage" -ForegroundColor Green
if (-not $PushToECR) {
    Write-Host 'No AWS changes made. To push this build to ECR, rerun with -PushToECR.' -ForegroundColor Yellow
    exit 0
}
if (-not (Get-Command aws -ErrorAction SilentlyContinue)) { throw 'AWS CLI not found.' }
$actualAccount = (& aws sts get-caller-identity --query Account --output text).Trim(); Assert-LastExit 'AWS identity check'
if ($actualAccount -ne $AccountId) { throw "AWS account mismatch: expected $AccountId, got $actualAccount" }
& aws ecr describe-repositories --repository-names $Repository --region $Region --output json | Out-Null
Assert-LastExit 'ECR repository check'
$registry = "$AccountId.dkr.ecr.$Region.amazonaws.com"
$remoteImage = "$registry/$Repository`:$tag"
& aws ecr get-login-password --region $Region | & docker login --username AWS --password-stdin $registry
Assert-LastExit 'Docker ECR login'
& docker tag $localImage $remoteImage; Assert-LastExit 'Docker tag'
& docker push $remoteImage; Assert-LastExit 'ECR push'
Write-Host "Pushed: $remoteImage" -ForegroundColor Green
Write-Host 'IMPORTANT: Image was NOT deployed to EC2. Existing running application and database were not modified.' -ForegroundColor Yellow
Write-Host 'Use the existing validated deployment/rollback helper only after confirming the correct build context and image digest.'
