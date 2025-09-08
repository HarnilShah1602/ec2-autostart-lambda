import boto3
import json
import socket
import base64
import requests

# Create EC2 client
ec2 = boto3.client("ec2", region_name="ap-south-1")  # Replace with your AWS region

# ------------------------
# Configuration variables
# ------------------------
INSTANCE_ID = "i-xxxxxxxxxxxxxxxxx"  # Replace with your EC2 Instance ID
BACKEND_HOST = "xx.xx.xx.xx"         # Replace with your backend server public IP/DNS
BACKEND_PORT = XXXX                  # Replace with your backend service port
BACKEND_URL = f"http://{BACKEND_HOST}:{BACKEND_PORT}/api/your-endpoint/"  
# Replace '/api/your-endpoint/' with your own backend API route

# Optional settings
MAX_WAIT_MINUTES = 10
RETRY_INTERVAL = 30


def is_backend_ready(host, port):
    """Check if backend is reachable."""
    try:
        with socket.create_connection((host, port), timeout=5):
            return True
    except Exception:
        return False


def lambda_handler(event, context):
    """Main Lambda entrypoint."""
    try:
        response = ec2.describe_instances(InstanceIds=[INSTANCE_ID])
        instance = response["Reservations"][0]["Instances"][0]
        state = instance["State"]["Name"]
    except Exception as e:
        return response_json(500, {"message": f"DescribeInstances failed: {str(e)}"})

    if state == "running":
        if is_backend_ready(BACKEND_HOST, BACKEND_PORT):
            return forward_request(event)
        else:
            return response_json(
                202,
                {"message": "Instance is running but backend still starting. Please retry shortly."},
            )

    elif state == "stopped":
        try:
            ec2.start_instances(InstanceIds=[INSTANCE_ID])
            return response_json(
                202, {"message": "Instance is starting. Please retry in 2–3 minutes."}
            )
        except Exception as e:
            return response_json(500, {"message": f"StartInstances failed: {str(e)}"})

    else:
        return response_json(200, {"message": f"Instance is {state}, please wait..."})


def forward_request(event):
    """Forward client request to backend."""
    try:
        headers = event.get("headers", {})
        body = event.get("body")

        if event.get("isBase64Encoded", False) and body:
            body = base64.b64decode(body)

        # Forward request to backend API
        resp = requests.post(BACKEND_URL, headers=headers, data=body)

        try:
            json_body = resp.json()
        except Exception:
            json_body = {"raw_response": resp.text}

        return response_json(resp.status_code, json_body)

    except Exception as e:
        return response_json(500, {"message": f"Error contacting backend: {str(e)}"})


def response_json(status, body_dict):
    """Helper function to return Lambda Proxy Integration response."""
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body_dict),
    }
