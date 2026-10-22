# Manual AWS Deployment Guide — Math Power App

This guide explains how to manually deploy the serverless application described by the Terraform configuration, using the AWS Management Console and AWS CLI where useful.

## 1. Architecture

- **Amazon S3** stores the static frontend files.
- **Amazon CloudFront** serves the frontend over HTTPS while keeping the S3 bucket private through Origin Access Control (OAC).
- **Amazon API Gateway HTTP API** exposes `POST /calculate`.
- **AWS Lambda** runs `lambda_function.py` using Python 3.11.
- **Amazon DynamoDB** stores calculation records.
- **AWS IAM** grants Lambda permission to write logs and access the DynamoDB table.
- **Amazon CloudWatch Logs** stores Lambda execution logs.

> Manual deployment creates resources separately. Do not deploy this stack with Terraform at the same time unless you have deliberately planned separate resource names and environments.

## 2. Prerequisites

1. An AWS account and permission to create IAM roles/policies, Lambda functions, DynamoDB tables, API Gateway APIs, S3 buckets, and CloudFront distributions.
2. The AWS region you intend to use. The Terraform default is `us-east-1` (US East, N. Virginia).
3. The Python file at `app/backend/lambda/lambda_function.py`.
4. Your frontend build/output files, including `index.html`.
5. A locally installed ZIP utility, or Python, to package the Lambda file.
6. (Optional) AWS CLI configured with an authorized profile.

Choose consistent names, for example:
- Project: `math-power-app`
- Environment: `dev`
- Lambda: `math-power-app-fn-dev`
- DynamoDB table: `math-power-app-calculations-dev`
- API: `math-power-app-api-dev`

S3 bucket names must be globally unique. Add a short random suffix, for example `math-power-app-web-dev-a1b2c3d4`.

## 3. Create the DynamoDB table

1. Open **AWS Console → DynamoDB → Tables → Create table**.
2. Table name: `math-power-app-calculations-dev`.
3. Partition key: `ID`, type **String**.
4. Select **On-demand** (`PAY_PER_REQUEST`) capacity.
5. Create the table and wait until its status is **Active**.
6. Open the table's **Additional settings** and leave point-in-time recovery disabled if matching the supplied Terraform configuration. For production data, consider enabling it.

The Lambda code must write items with an `ID` string attribute. Confirm the attribute names and data types used in `lambda_function.py` match this table schema.

## 4. Create the Lambda execution IAM role

1. Open **IAM → Roles → Create role**.
2. Trusted entity: **AWS service**; use case: **Lambda**.
3. Name the role `math-power-app-lambda-exec-dev`.
4. Attach the AWS managed policy `AWSLambdaBasicExecutionRole` for CloudWatch Logs.
5. Create the role.
6. Open the role → **Add permissions → Create inline policy → JSON**.
7. Add the following policy, replacing the table ARN with the ARN of your actual table:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:PutItem",
        "dynamodb:GetItem",
        "dynamodb:UpdateItem"
      ],
      "Resource": "arn:aws:dynamodb:us-east-1:YOUR_ACCOUNT_ID:table/math-power-app-calculations-dev"
    }
  ]
}
```

8. Name the policy `math-power-app-dynamodb-policy`.

Use your actual AWS account ID, region, and table ARN. Grant only the actions the code needs. If the function also queries or scans the table, add those permissions only when required.

## 5. Package the Python Lambda function

From the repository root, run:

```bash
cd app/backend/lambda
python -m py_compile lambda_function.py
zip lambda_payload.zip lambda_function.py
```

This creates `lambda_payload.zip` containing `lambda_function.py` at the ZIP root, which is required for the handler `lambda_function.lambda_handler`.

If using Windows without `zip`, select `lambda_function.py` in File Explorer, compress it to a ZIP, and verify that the file is at the ZIP root—not inside an extra parent folder.

If the function imports third-party packages, install them into a packaging directory and ZIP the dependencies together with the handler. The AWS-provided `boto3` library is available in the Python Lambda runtime, but bundling a tested dependency version may be preferable for reproducible builds.

## 6. Create the Lambda function

1. Open **AWS Console → Lambda → Create function**.
2. Choose **Author from scratch**.
3. Function name: `math-power-app-fn-dev`.
4. Runtime: **Python 3.11**.
5. Architecture: choose the architecture compatible with your packaged dependencies (typically `x86_64` if unsure).
6. Under **Permissions**, choose **Use an existing role** and select `math-power-app-lambda-exec-dev`.
7. Create the function.
8. In **Code → Upload from → .zip file**, upload `lambda_payload.zip`.
9. In **Configuration → General configuration → Edit**, set:
   - Memory: `128 MB`
   - Timeout: `10 seconds`
10. In **Configuration → Environment variables**, add:
    - Key: `TABLE_NAME`
    - Value: `math-power-app-calculations-dev`
11. Save changes.

### Test Lambda

Create a test event that matches the JSON input expected by your `lambda_handler`. Select **Test** and inspect the response and execution log.

The correct test payload depends on the handler implementation; do not assume a particular request shape. Resolve any missing IAM permissions, missing environment variables, import errors, or handler errors before configuring API Gateway.

## 7. Create the API Gateway HTTP API

1. Open **API Gateway → Create API → HTTP API → Build**.
2. Add an integration for **Lambda** and select `math-power-app-fn-dev` in the same AWS region.
3. Name the API `math-power-app-api-dev`.
4. Configure a route:
   - Method: `POST`
   - Path: `/calculate`
   - Integration: the Lambda function above
5. Create a `$default` stage and enable **Auto-deploy**.
6. Configure CORS:
   - Allowed origins: your actual frontend origin. For initial testing, `*` is possible, but restrict it before production.
   - Allowed methods: `POST`, `GET`, `OPTIONS` if needed.
   - Allowed headers: `content-type`, `authorization` if needed.
7. Save/deploy the API configuration.

The API Gateway console commonly adds Lambda invocation permission when you create the Lambda integration. Verify the Lambda function's **Configuration → Permissions** includes a resource-based permission allowing `apigateway.amazonaws.com` to invoke it. If not, add permission for the API's execution ARN and the appropriate route/stage scope.

Copy the API's **Invoke URL**. Your endpoint will look like:

```text
https://API_ID.execute-api.us-east-1.amazonaws.com/calculate
```

For a `$default` stage, the stage name is not part of the URL.

### Test the API

Use the actual request JSON required by your Lambda:

```bash
curl -i -X POST "https://API_ID.execute-api.us-east-1.amazonaws.com/calculate" \
  -H "Content-Type: application/json" \
  -d '{"REPLACE_WITH":"YOUR_HANDLER_INPUT"}'
```

The JSON above is a placeholder, not a guaranteed valid payload. Replace it with fields expected by `lambda_function.py`. Confirm the HTTP status and response body, then inspect **CloudWatch → Log groups → `/aws/lambda/math-power-app-fn-dev`** if there is an error.

## 8. Create the private S3 frontend bucket

1. Open **S3 → Create bucket**.
2. Choose a globally unique bucket name, for example `math-power-app-web-dev-a1b2c3d4`.
3. Choose the intended region.
4. Keep **Block all public access** enabled.
5. Create the bucket.
6. Upload the built frontend files, including `index.html`, keeping the intended directory structure.
7. Do not enable public-read ACLs or make the bucket public.

If the frontend calls the API, configure it to use the API Gateway invoke URL from Step 7. For example, set the frontend's API base URL to `https://API_ID.execute-api.us-east-1.amazonaws.com`. Rebuild the frontend if that URL is injected at build time, then upload the rebuilt files.

## 9. Create CloudFront Origin Access Control (OAC)

1. Open **CloudFront → Origin access → Origin access controls → Create control setting** (the exact console labels may vary).
2. Name it `math-power-app-oac-dev`.
3. Origin type: **S3**.
4. Signing behavior: **Sign requests (recommended)**.
5. Signing protocol: **SigV4**.
6. Create the OAC.

## 10. Create the CloudFront distribution

1. Open **CloudFront → Distributions → Create distribution**.
2. Origin domain: select the S3 bucket's regional REST endpoint. Do not use an S3 website endpoint for an OAC origin.
3. Origin access: select the OAC created in Step 9.
4. Default root object: `index.html`.
5. Viewer protocol policy: **Redirect HTTP to HTTPS**.
6. Allow `GET`, `HEAD`, and optionally `OPTIONS`; cache `GET` and `HEAD`.
7. For a single-page app, configure the needed error handling only if appropriate. The Terraform example maps 403 to `/index.html` with a 200 response; this is convenient for client-side routes but can also mask genuine missing-file/permission errors.
8. Create the distribution and wait until its status is **Deployed**.

### Allow CloudFront to read from S3

After the distribution exists, add a bucket policy under **S3 → bucket → Permissions → Bucket policy**. Replace the placeholders:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowCloudFrontServicePrincipalReadOnly",
      "Effect": "Allow",
      "Principal": {
        "Service": "cloudfront.amazonaws.com"
      },
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::YOUR_BUCKET_NAME/*",
      "Condition": {
        "StringEquals": {
          "AWS:SourceArn": "arn:aws:cloudfront::YOUR_ACCOUNT_ID:distribution/YOUR_DISTRIBUTION_ID"
        }
      }
    }
  ]
}
```

Keep S3 Block Public Access enabled. This policy allows the specified CloudFront distribution to read objects; it does not make the bucket public.

Copy the CloudFront **Distribution domain name**, for example `dxxxxxxxxxxxxx.cloudfront.net`, and open `https://YOUR_DISTRIBUTION_DOMAIN` to test the frontend.

## 11. Verify end-to-end behavior

- [ ] DynamoDB table is **Active** and has partition key `ID` (String).
- [ ] Lambda uses Python 3.11, the expected handler, and the correct execution role.
- [ ] Lambda environment variable `TABLE_NAME` matches the real table name.
- [ ] A Lambda console test succeeds.
- [ ] API Gateway has `POST /calculate` integrated with the intended Lambda.
- [ ] API Gateway has permission to invoke the function.
- [ ] A `curl` request using the handler's real input schema returns the expected result.
- [ ] A calculation record appears in DynamoDB if the handler is designed to persist it.
- [ ] The S3 bucket remains private.
- [ ] CloudFront distribution is deployed and the frontend loads over HTTPS.
- [ ] Browser developer tools show no CORS errors when the frontend calls the API.
- [ ] CloudWatch logs show no unhandled exceptions.

## 12. Common troubleshooting

| Symptom | What to check |
|---|---|
| Lambda `Handler not found` | ZIP contains `lambda_function.py` at its root and the handler is `lambda_function.lambda_handler`. |
| DynamoDB `AccessDeniedException` | Execution role policy uses the correct table ARN and grants the required action. |
| DynamoDB validation error | The item includes a string `ID` attribute and matches the table key schema. |
| API returns `500` | Inspect Lambda CloudWatch logs, test the function directly, and validate the request body. |
| API returns `403` | Check invoke URL, route/method, API deployment, and Lambda resource-based invocation permission. |
| Browser CORS error | Check API CORS settings, frontend origin, request headers, and whether the Lambda response is valid for the HTTP API payload format. |
| CloudFront returns `403` | Verify OAC is attached, the bucket policy has the correct distribution ARN, the object exists, and `index.html` is at the bucket root. |
| Frontend still shows old files | Invalidate the CloudFront cache or use versioned filenames/cache headers for deployments. |

## 13. Security and cost notes

- Restrict API CORS origins to the real frontend domain for production.
- Add authentication and authorization if the API should not be public. CORS is not an access-control mechanism.
- Keep S3 private and use CloudFront OAC.
- Give Lambda only the IAM actions and resource access it needs.
- Set CloudWatch log retention to a suitable period and consider alarms for errors and unexpected usage.
- `PAY_PER_REQUEST` avoids provisioned DynamoDB capacity, but reads/writes and storage can still incur charges.
- Lambda, API Gateway, CloudFront, S3, data transfer, logs, and other AWS services may incur costs. Free-tier eligibility and quotas vary by account, date, region, and usage; do not assume the entire stack is free.
- The Terraform S3 bucket has `force_destroy = true`. This is destructive when Terraform deletes the bucket; manual S3 deletion should also be done only when its contents are no longer needed.

## 14. Manual deployment checklist

- [ ] DynamoDB table created
- [ ] Lambda execution role and least-privilege policy created
- [ ] Lambda ZIP packaged and uploaded
- [ ] Lambda environment variable and configuration set
- [ ] Lambda tested
- [ ] API Gateway HTTP API, route, stage, CORS, and invoke permission configured
- [ ] API tested with the real payload schema
- [ ] Private S3 bucket created and frontend uploaded
- [ ] CloudFront OAC and distribution created
- [ ] CloudFront bucket policy added
- [ ] Frontend and API tested end to end
- [ ] Cost and security settings reviewed

---

**Deployment values to record**

| Item | Value |
|---|---|
| AWS Region | `us-east-1` (or your chosen region) |
| DynamoDB table | `math-power-app-calculations-dev` |
| Lambda function | `math-power-app-fn-dev` |
| Lambda role | `math-power-app-lambda-exec-dev` |
| API invoke URL | Fill in after creating API |
| S3 bucket | Fill in after creating bucket |
| CloudFront domain | Fill in after distribution deploys |
