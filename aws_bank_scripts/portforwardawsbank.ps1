$Region = "ap-southeast-2"
$InstanceId = "i-045564fc5ba01cfb2"

Start-Process "http://localhost:17005/"

aws ssm start-session `
  --target $InstanceId `
  --document-name AWS-StartPortForwardingSession `
  --parameters "portNumber=7005,localPortNumber=17005" `
  --region $Region