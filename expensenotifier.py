import boto3
import json
from datetime import datetime, timedelta
from decimal import Decimal

# AWS clients
ce = boto3.client('ce')  # Cost Explorer
dynamodb = boto3.resource('dynamodb')
sns = boto3.client('sns')

# Constants
TABLE_NAME = 'DailyCostUsage'
TOPIC_ARN = 'arn:aws:sns:ap-south-1:924221118697:CloudExpenseEmailTopic'
DASHBOARD_URL = 'http://expensetrackersiddhesh.s3-website.ap-south-1.amazonaws.com'

def lambda_handler(event, context):
    today = datetime.utcnow().date()
    yesterday = today - timedelta(days=1)
    
    start = yesterday.strftime('%Y-%m-%d')
    end = today.strftime('%Y-%m-%d')

    try:
        # Fetch cost from AWS Cost Explorer
        response = ce.get_cost_and_usage(
            TimePeriod={'Start': start, 'End': end},
            Granularity='DAILY',
            Metrics=['UnblendedCost'],
            GroupBy=[{'Type': 'DIMENSION', 'Key': 'SERVICE'}]
        )

        total_cost = Decimal('0.0')
        services = {}

        for group in response['ResultsByTime'][0]['Groups']:
            service = group['Keys'][0]
            amount_str = group['Metrics']['UnblendedCost']['Amount']
            amount = Decimal(amount_str)
            services[service] = amount
            total_cost += amount

        # Save to DynamoDB
        table = dynamodb.Table("DailyCostUsage")
        table.put_item(Item={
            'date': start,
            'totalCost': total_cost,
            'serviceBreakdown': services
        })

        # Construct plain text message
        message = f"AWS usage on {start}: ${round(total_cost, 4)}\n\nBreakdown:\n"
        for service, cost in services.items():
            message += f"- {service}: ${round(cost, 4)}\n"
        
        message += f"\n📊 View full report here: {DASHBOARD_URL}"

        # Send email via SNS
        sns.publish(
            TopicArn=TOPIC_ARN,
            Subject=f"Daily AWS Cost Report - {start}",
            Message=message
        )

        return {
            'statusCode': 200,
            'body': json.dumps('Success: Daily AWS cost emailed and stored.')
        }

    except Exception as e:
        print(f"Error: {e}")
        return {
            'statusCode': 500,
            'body': json.dumps(f"Error: {str(e)}")
        }
