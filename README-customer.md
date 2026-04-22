# Cross-Account AgentCore Runtime Invocation

Account A = hosts AgentCore Runtime (e.g. 781978598287)
Account B = runs FastAPI application (e.g. 667984336738)

## 1. Create cross-account IAM role in Account A

Create a role that Account B can assume.

Trust policy:
```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Principal": {
                "AWS": "arn:aws:iam::<ACCOUNT_B>:root"
            },
            "Action": "sts:AssumeRole"
        }
    ]
}
```

Permissions policy:
```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": "bedrock-agentcore:InvokeAgentRuntime",
            "Resource": "arn:aws:bedrock-agentcore:us-east-1:<ACCOUNT_A>:runtime/*"
        }
    ]
}
```

```
aws iam create-role \
  --role-name CrossAccountAgentCoreInvokeRole \
  --assume-role-policy-document file://trust-policy.json

aws iam put-role-policy \
  --role-name CrossAccountAgentCoreInvokeRole \
  --policy-name AgentCoreInvokePolicy \
  --policy-document file://invoke-policy.json
```

## 2. Grant Account B permission to assume the role

The IAM principal in Account B (e.g. the Kubernetes service account role used by FastAPI) needs:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": "sts:AssumeRole",
            "Resource": "arn:aws:iam::<ACCOUNT_A>:role/CrossAccountAgentCoreInvokeRole"
        }
    ]
}
```

## 3. Invoke from Account B (FastAPI code)

```python
import boto3
import json

REGION = "us-east-1"
CROSS_ACCOUNT_ROLE_ARN = "arn:aws:iam::<ACCOUNT_A>:role/CrossAccountAgentCoreInvokeRole"
AGENT_RUNTIME_ARN = "arn:aws:bedrock-agentcore:us-east-1:<ACCOUNT_A>:runtime/<YOUR_RUNTIME_ID>"

# Step 1: Assume role in Account A
sts = boto3.client("sts", region_name=REGION)
assumed = sts.assume_role(
    RoleArn=CROSS_ACCOUNT_ROLE_ARN,
    RoleSessionName="FastAPIAgentCoreSession",
    DurationSeconds=900,
)
creds = assumed["Credentials"]

# Step 2: Create AgentCore client with assumed credentials
agent_core_client = boto3.client(
    "bedrock-agentcore",
    region_name=REGION,
    aws_access_key_id=creds["AccessKeyId"],
    aws_secret_access_key=creds["SecretAccessKey"],
    aws_session_token=creds["SessionToken"],
)

# Step 3: Invoke
payload = json.dumps({"input": {"prompt": "Hello from Account B!"}})
session_id = "your-unique-session-id-must-be-33-chars-or-more"

response = agent_core_client.invoke_agent_runtime(
    agentRuntimeArn=AGENT_RUNTIME_ARN,
    runtimeSessionId=session_id,
    payload=payload,
    qualifier="DEFAULT",
)

response_body = response["response"].read()
result = json.loads(response_body)
print(result)
```

## References

- [Invoke an AgentCore Runtime agent](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-invoke-agent.html)
- [Get started without the AgentCore CLI](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/getting-started-custom.html)
- [IAM Permissions for AgentCore Runtime](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/security-iam.html)
