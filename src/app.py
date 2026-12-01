"""API handler for the serverless resume API."""
import json
import os
from decimal import Decimal
import boto3
from boto3.dynamodb.conditions import Key

table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])
SECTIONS = ("personal", "experience", "education", "skills")

def _json_safe(value):
    if isinstance(value, Decimal):
        return int(value) if value % 1 == 0 else float(value)
    if isinstance(value, dict):
        return {k: _json_safe(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_json_safe(v) for v in value]
    return value

def _load_resume():
    result = table.query(KeyConditionExpression=Key("PK").eq("RESUME"), ConsistentRead=True)
    rows = result.get("Items", [])
    while result.get("LastEvaluatedKey"):
        result = table.query(KeyConditionExpression=Key("PK").eq("RESUME"), ConsistentRead=True, ExclusiveStartKey=result["LastEvaluatedKey"])
        rows.extend(result.get("Items", []))
    return {row["SK"]: row["data"] for row in rows}

def _response(status, payload):
    return {"statusCode": status, "headers": {"Content-Type": "application/json", "Cache-Control": "no-store"}, "body": json.dumps(_json_safe(payload), ensure_ascii=False)}

def lambda_handler(event, context):
    route = event.get("path", "/").rstrip("/").split("/")[-1].lower()
    if route not in (*SECTIONS, "resume"):
        return _response(404, {"message": "Not found"})
    try:
        resume = _load_resume()
    except Exception:
        return _response(500, {"message": "Unable to load resume data"})
    if route == "resume":
        return _response(200, {section: resume.get(section) for section in SECTIONS})
    if route not in resume:
        return _response(404, {"message": "Resume section not found"})
    return _response(200, resume[route])
