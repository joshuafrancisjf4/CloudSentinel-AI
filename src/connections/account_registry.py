
from datetime import datetime, timezone
from uuid import uuid4

from connections.external_id import generate_external_id


def register_aws_account(
    customer_name,
    aws_account_id,
    role_arn=None
):
    """
    Register an AWS account connection.

    Creates a local registration record.
    Does not connect to AWS.
    """

    if not aws_account_id.isdigit() or len(aws_account_id) != 12:
        raise ValueError("AWS Account ID must contain 12 digits.")

    if not customer_name.strip():
        raise ValueError("Customer name cannot be empty.")

    connection = {
        "connection_id": str(uuid4()),
        "customer_name": customer_name.strip(),
        "aws_account_id": aws_account_id,
        "role_arn": role_arn,
        "external_id": generate_external_id(),
        "status": "pending",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "last_scan_at": None
    }

    return connection
