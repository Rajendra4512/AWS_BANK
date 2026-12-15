#Requires -Version 5.1
[CmdletBinding()]
param(
    [string]$Region = 'ap-southeast-2',
    [string]$AccountId = '213473482400',
    [string]$InstanceId = 'i-045564fc5ba01cfb2',
    [string]$BudgetName = 'aws-bank-development-monthly'
)
$ErrorActionPreference = 'Stop'
if (-not (Get-Command aws -ErrorAction SilentlyContinue)) { throw 'AWS CLI not found.' }
$actual = (& aws sts get-caller-identity --query Account --output text).Trim()
if ($LASTEXITCODE -ne 0 -or $actual -ne $AccountId) { throw "AWS identity mismatch or unavailable. Expected account $AccountId; got $actual" }
$logDir = Join-Path (Get-Location) 'aws_cost_audit_logs'
New-Item -ItemType Directory -Path $logDir -Force | Out-Null
$log = Join-Path $logDir ("aws-inventory-" + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.txt')
Start-Transcript -Path $log | Out-Null
try {
    function Section([string]$Title, [string[]]$AwsArgs) {
        Write-Host "`n=== $Title ===" -ForegroundColor Cyan
        & aws @AwsArgs
        if ($LASTEXITCODE -ne 0) { Write-Warning "$Title query failed (exit code $LASTEXITCODE)." }
    }
    Section 'EC2 instances' @('ec2','describe-instances','--region',$Region,'--query','Reservations[].Instances[].{ID:InstanceId,State:State.Name,Type:InstanceType,PublicIP:PublicIpAddress}','--output','table')
    Section 'EBS volumes' @('ec2','describe-volumes','--region',$Region,'--query','Volumes[].{ID:VolumeId,GiB:Size,Type:VolumeType,State:State,Encrypted:Encrypted}','--output','table')
    Section 'Snapshots owned by account' @('ec2','describe-snapshots','--owner-ids','self','--region',$Region,'--query','Snapshots[].{ID:SnapshotId,GiB:VolumeSize,State:State}','--output','table')
    Section 'Elastic IPs' @('ec2','describe-addresses','--region',$Region,'--query','Addresses[].{IP:PublicIp,Allocation:AllocationId}','--output','table')
    Section 'NAT gateways' @('ec2','describe-nat-gateways','--region',$Region,'--query','NatGateways[].{ID:NatGatewayId,State:State}','--output','table')
    Section 'Load balancers' @('elbv2','describe-load-balancers','--region',$Region,'--query','LoadBalancers[].{Name:LoadBalancerName,Type:Type,State:State.Code}','--output','table')
    Section 'RDS databases' @('rds','describe-db-instances','--region',$Region,'--query','DBInstances[].{ID:DBInstanceIdentifier,Status:DBInstanceStatus}','--output','table')
    Section 'ECR repositories' @('ecr','describe-repositories','--region',$Region,'--query','repositories[].{Name:repositoryName}','--output','table')
    Section 'S3 buckets (global)' @('s3api','list-buckets','--query','Buckets[].{Name:Name}','--output','table')
    Section 'CloudWatch alarms' @('cloudwatch','describe-alarms','--region',$Region,'--query','MetricAlarms[].{Name:AlarmName,State:StateValue}','--output','table')
    Section 'CloudWatch log groups' @('logs','describe-log-groups','--region',$Region,'--query','logGroups[].{Name:logGroupName,StoredBytes:storedBytes,RetentionDays:retentionInDays}','--output','table')
    Section 'Lambda functions' @('lambda','list-functions','--region',$Region,'--query','Functions[].{Name:FunctionName}','--output','table')
    Section 'Monthly AWS budget' @('budgets','describe-budget','--account-id',$AccountId,'--budget-name',$BudgetName,'--query','Budget.{Limit:BudgetLimit.Amount,Actual:CalculatedSpend.ActualSpend.Amount}','--output','table')
    $start = (Get-Date -Day 1).ToString('yyyy-MM-dd')
    $end = (Get-Date).AddDays(1).ToString('yyyy-MM-dd')
    Section 'Cost Explorer total month-to-date (may be delayed; estimated)' @('ce','get-cost-and-usage','--time-period',"Start=$start,End=$end",'--granularity','MONTHLY','--metrics','UnblendedCost','--query','ResultsByTime[].{Period:TimePeriod.Start,Total:Total.UnblendedCost.Amount,Estimated:Estimated}','--output','table')
    Section 'Cost Explorer by service (all regions)' @('ce','get-cost-and-usage','--time-period',"Start=$start,End=$end",'--granularity','MONTHLY','--metrics','UnblendedCost','--group-by','Type=DIMENSION,Key=SERVICE','--query','ResultsByTime[].Groups[].{Service:Keys[0],USD:Metrics.UnblendedCost.Amount}','--output','table')
    Write-Host "`n=== COST REDUCTION REVIEW ===" -ForegroundColor Yellow
    Write-Host '1. Stop EC2 when not using AWS_BANK (compute stops billing; EBS remains billed).'
    Write-Host '2. Review EBS capacity: 50 GiB provisioned; do not delete or shrink without a verified backup.'
    Write-Host '3. Review ECR image retention and S3 object sizes; never delete Terraform state or active images blindly.'
    Write-Host '4. Review snapshots, public IPv4, NAT gateways and load balancers for ongoing charges.'
    Write-Host '5. Cost Explorer figures may lag and are not a hard cap; $20 budget alerts do not stop billing.'
    Write-Host '6. This audit covers regional resources in Sydney and globally listed S3; check other regions and Billing for completeness.'
    Write-Host "Audit saved to: $log"
} finally { Stop-Transcript | Out-Null }
