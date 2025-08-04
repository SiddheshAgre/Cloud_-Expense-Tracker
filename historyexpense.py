import boto3
import json
from boto3.dynamodb.conditions import Key
from decimal import Decimal
from datetime import datetime

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table("DailyCostUsage")

def decimal_default(obj):
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError

def lambda_handler(event, context):
    try:
        # Fetch all cost entries (scan entire table)
        response = table.scan()

        # Get items sorted by date (newest first)
        items = sorted(response.get('Items', []), key=lambda x: x['date'], reverse=True)

        return {
            'statusCode': 200,
            'headers': {
                'Access-Control-Allow-Origin': '*',  # CORS support
                'Content-Type': 'application/json'
            },
            'body': json.dumps(items, default=decimal_default)
        }

    except Exception as e:
        print(f"Error fetching cost history: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({"error": str(e)})
        }
