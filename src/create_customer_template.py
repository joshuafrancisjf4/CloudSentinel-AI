
import json
import yaml

from connections.external_id import generate_external_id
from connections.cloudformation_generator import (
    generate_cloudformation_template
)

BACKEND_ROLE_ARN = (
    "arn:aws:iam::980417506449:role/CloudSentinelBackendRole"
)

# Generate a unique External ID for this connection.
external_id = generate_external_id()

# Generate the customer's IAM role template.
template = generate_cloudformation_template(
    backend_role_arn=BACKEND_ROLE_ARN,
    external_id=external_id
)

# Save the CloudFormation template.
with open(
    "customer_role_template.yaml",
    "w",
    encoding="utf-8"
) as file:
    yaml.safe_dump(template, file, sort_keys=False)

# Save the External ID separately.
with open(
    "customer_external_id.txt",
    "w",
    encoding="utf-8"
) as file:
    file.write(external_id)

print("Customer CloudFormation template generated!")
print("Template: customer_role_template.yaml")
print("External ID saved separately.")
