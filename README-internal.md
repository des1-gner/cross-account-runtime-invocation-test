# Cross-Account AgentCore Runtime Invocation (Internal Test Guide)

Account A = agent host
Account B = invoker

## 1. Deploy agent in Account A

```
isengardcli assume <ACCOUNT_A>
cd cross-account-agentcore/agent
pip install -r requirements.txt
pip install bedrock-agentcore-starter-toolkit
agentcore configure -e agent.py --name cross_acct_test
agentcore launch
```

Save the Agent Runtime ARN from the output.

## 2. Verify agent works (still Account A)

```
agentcore invoke '{"prompt": "Hello"}'
```

## 3. Create cross-account role in Account A

Replace `<ACCOUNT_B>` in `iam/trust-policy.json` and `<ACCOUNT_A>` in `iam/invoke-policy.json`, then:

```
cd ~/Desktop/runtime
aws iam create-role \
  --role-name CrossAccountAgentCoreInvokeRole \
  --assume-role-policy-document file://cross-account-agentcore/iam/trust-policy.json

aws iam put-role-policy \
  --role-name CrossAccountAgentCoreInvokeRole \
  --policy-name AgentCoreInvokePolicy \
  --policy-document file://cross-account-agentcore/iam/invoke-policy.json
```

## 4. Test from Account B

Update `test_invoke.py`:
- Set `AGENT_RUNTIME_ARN` to the ARN from step 1
- Set `<ACCOUNT_A>` in `CROSS_ACCOUNT_ROLE_ARN`

```
isengardcli assume <ACCOUNT_B>
cd ~/Desktop/runtime
python3 cross-account-agentcore/test_invoke.py
```

## 5. Cleanup

```
isengardcli assume <ACCOUNT_A>
cd ~/Desktop/runtime/cross-account-agentcore/agent
agentcore destroy
cd ~/Desktop/runtime
aws iam delete-role-policy --role-name CrossAccountAgentCoreInvokeRole --policy-name AgentCoreInvokePolicy
aws iam delete-role --role-name CrossAccountAgentCoreInvokeRole
```
