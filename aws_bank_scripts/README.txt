AWS_BANK PowerShell scripts - Sydney / ap-southeast-2

Run from PowerShell in the folder containing these files.

1. Local rebuild only (no AWS deployment):
   .\01-Rebuild-AWSBank.ps1
   Push image to ECR (no EC2 deployment):
   .\01-Rebuild-AWSBank.ps1 -PushToECR
   If Dockerfile isn't in project root, specify -Dockerfile and -BuildContext.
   The script intentionally does not invoke an unknown remote deployment-helper interface.

2. Read-only resource and cost audit:
   .\02-Check-AWS-Status-Cost.ps1
   Transcript logs are saved in ./aws_cost_audit_logs relative to current working directory.

3. Preview EC2 stop:
   .\03-Stop-AWSBank.ps1
   Actually stop EC2:
   .\03-Stop-AWSBank.ps1 -ConfirmStop

4. Preview EC2 start:
   .\04-Start-AWSBank.ps1
   Actually start EC2:
   .\04-Start-AWSBank.ps1 -ConfirmStart
   Start SSM tunnel after EC2 is running:
   .\04-Start-AWSBank.ps1 -OpenPortForward
   Access http://127.0.0.1:17005/ while tunnel remains open.

Scope: stop/start affect only EC2 instance i-045564fc5ba01cfb2, not all AWS account services.
EBS, S3, ECR and CloudWatch can continue billing while EC2 is stopped.
All scripts validate AWS account identity before AWS-changing operations.
Check Dockerfile path/build context before building. Existing deployment is not overwritten by rebuild script.
