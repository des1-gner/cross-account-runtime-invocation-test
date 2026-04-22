import boto3
import json

AGENT_RUNTIME_ARN = "<AGENT_RUNTIME_ARN>"
REGION = "us-east-1"
CROSS_ACCOUNT_ROLE_ARN = "arn:aws:iam::<ACCOUNT_A>:role/CrossAccountAgentCoreInvokeRole"


def main():
    sts = boto3.client("sts", region_name=REGION)
    caller = sts.get_caller_identity()
    print(f"Current identity (Account B):")
    print(f"  Account: {caller['Account']}")
    print(f"  Arn:     {caller['Arn']}")
    print()

    print(f"Assuming role: {CROSS_ACCOUNT_ROLE_ARN}")
    assumed = sts.assume_role(
        RoleArn=CROSS_ACCOUNT_ROLE_ARN,
        RoleSessionName="CrossAccountAgentCoreTest",
        DurationSeconds=900,
    )
    creds = assumed["Credentials"]

    sts_a = boto3.client(
        "sts",
        region_name=REGION,
        aws_access_key_id=creds["AccessKeyId"],
        aws_secret_access_key=creds["SecretAccessKey"],
        aws_session_token=creds["SessionToken"],
    )
    caller_a = sts_a.get_caller_identity()
    print(f"  Assumed into Account: {caller_a['Account']}")
    print(f"  Assumed Arn:          {caller_a['Arn']}")
    print()

    agent_core_client = boto3.client(
        "bedrock-agentcore",
        region_name=REGION,
        aws_access_key_id=creds["AccessKeyId"],
        aws_secret_access_key=creds["SecretAccessKey"],
        aws_session_token=creds["SessionToken"],
    )

    payload = json.dumps({"input": {"prompt": "Hello from Account B!"}})
    session_id = "dfmeoagmreaklgmrkleafremoigrmtesogmtrskhmtkrlshmt"

    print(f"Invoking AgentCore Runtime:")
    print(f"  ARN:        {AGENT_RUNTIME_ARN}")
    print(f"  Payload:    {payload}")
    print()

    response = agent_core_client.invoke_agent_runtime(
        agentRuntimeArn=AGENT_RUNTIME_ARN,
        runtimeSessionId=session_id,
        payload=payload,
        qualifier="DEFAULT",
    )

    response_body = response["response"].read()
    response_data = json.loads(response_body)
    print("Agent Response:", response_data)
    print()
    print("Cross-account invocation successful!")


if __name__ == "__main__":
    main()
