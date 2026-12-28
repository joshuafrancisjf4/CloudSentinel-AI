
from connections.customer_session import assume_customer_role
from pathlib import Path

# Your customer role in the current AWS account
CUSTOMER_ROLE_ARN = (
    "arn:aws:iam::980417506449:role/CloudSentinelReadOnlyRole"
)

# Read the External ID generated for this connection.
EXTERNAL_ID = Path("customer_external_id.txt").read_text(
    encoding="utf-8"
).strip()

# Assume the customer role.
session = assume_customer_role(
    role_arn=CUSTOMER_ROLE_ARN,
    external_id=EXTERNAL_ID
)

# Verify the identity.
sts = session.client("sts")
identity = sts.get_caller_identity()

print("Customer connection successful!")
print("Account:", identity["Account"])
print("Role ARN:", identity["Arn"])

# Test read-only EC2 discovery access.
ec2 = session.client("ec2")
response = ec2.describe_instances(MaxResults=5)

print("EC2 discovery permission: SUCCESS")
