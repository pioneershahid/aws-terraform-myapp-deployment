"""
Lambda function for Math Calculation app
Calculates base^exponent, writes result to DynamoDB, and returns response with CORS headers.
Zero-cost, AWS Free Tier compatible.
"""
import json
import math
import time
import os
import boto3

# Initialize DynamoDB client outside the handler for connection reuse
dynamodb = boto3.resource('dynamodb')
table_name = os.environ.get('TABLE_NAME', 'MathCalculations')
table = dynamodb.Table(table_name)

def lambda_handler(event, context):
    try:
        # Handle API Gateway payload
        body = event.get('body')
        if isinstance(body, str):
            data = json.loads(body)
        elif isinstance(body, dict):
            data = body
        else:
            data = event

        base = float(data.get('base', 0))
        exponent = float(data.get('exponent', 0))

        # Perform calculation safely
        try:
            result = math.pow(base, exponent)
            if math.isinf(result) or math.isnan(result):
                result_str = "Number out of range"
            else:
                result_str = str(result)
        except OverflowError:
            result_str = "Overflow: Number too large"

        timestamp = int(time.time())
        item_id = f"{timestamp}_{int(base)}_{int(exponent)}"

        # Save calculation to DynamoDB
        table.put_item(
            Item={
                'ID': item_id,
                'Base': str(base),
                'Exponent': str(exponent),
                'Result': result_str,
                'Timestamp': timestamp
            }
        )

        response_body = f"Your result is {result_str}"

        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type,Authorization',
                'Access-Control-Allow-Methods': 'OPTIONS,POST,GET'
            },
            'body': json.dumps({'body': response_body, 'result': result_str})
        }

    except Exception as e:
        print(f"Error processing request: {str(e)}")
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': str(e)})
        }
