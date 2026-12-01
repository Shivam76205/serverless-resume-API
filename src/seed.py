"""CloudFormation custom resource that seeds bundled JSON into DynamoDB."""
import json
import os
import urllib.request
import boto3

table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])

def _send(event, context, status, reason=None):
    body = json.dumps({"Status": status, "Reason": reason or f"See CloudWatch log stream: {context.log_stream_name}", "PhysicalResourceId": event.get("PhysicalResourceId", "resume-seed"), "StackId": event["StackId"], "RequestId": event["RequestId"], "LogicalResourceId": event["LogicalResourceId"], "NoEcho": True, "Data": {}}).encode()
    req = urllib.request.Request(event["ResponseURL"], data=body, headers={"content-type": "", "content-length": str(len(body))}, method="PUT")
    with urllib.request.urlopen(req, timeout=10) as response:
        response.read()

def lambda_handler(event, context):
    if event["RequestType"] != "Delete":
        try:
            with open(os.path.join(os.path.dirname(__file__), "resume.json"), encoding="utf-8") as src:
                data = json.load(src)
            for section, value in data.items():
                table.put_item(Item={"PK": "RESUME", "SK": section, "data": value})
        except Exception as error:
            _send(event, context, "FAILED", str(error))
            raise
    _send(event, context, "SUCCESS")
