# EC2 Auto-Start Lambda Function

This AWS Lambda function automatically starts an EC2 instance when invoked (via API Gateway or another trigger) and forwards the incoming request to a backend service.

## How it Works
- Checks EC2 instance state:
  - If **stopped** → starts the instance.
  - If **running** → forwards request to backend API.
- Uses a CloudWatch alarm to stop the instance automatically if **CPU < 20% for 5 minutes**.

## Setup
1. Replace the placeholders in `lambda_function.py`:
   - `INSTANCE_ID` → your EC2 instance ID
   - `BACKEND_HOST` → your backend IP or DNS
   - `BACKEND_PORT` → backend port
   - `BACKEND_URL` → your backend API endpoint
2. Deploy the Lambda with an IAM role that has:
   - `ec2:DescribeInstances`
   - `ec2:StartInstances`
3. Configure API Gateway (optional) to expose it as an endpoint.
4. Create a CloudWatch alarm to stop the EC2 instance when idle.

## Benefits
- Clients can access backend services via API without managing infrastructure.
- Instance runs **only when needed** → cost savings.
- Fully automated using **AWS Lambda + EC2 + CloudWatch**.
