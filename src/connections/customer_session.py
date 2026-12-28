
import boto3


def assume_customer_role(role_arn, external_id, region="ap-south-1"):
    """
    Assume a customer's read-only IAM role through
    the CloudSentinel backend identity.
    """

    from connections.aws_session import get_backend_session

    backend_session = get_backend_session()
    sts = backend_session.client("sts", region_name=region)

    response = sts.assume_role(
        RoleArn=role_arn,
        RoleSessionName="CloudSentinelCustomerScan",
        ExternalId=external_id
    )

    credentials = response["Credentials"]

    customer_session = boto3.Session(
        aws_access_key_id=credentials["AccessKeyId"],
        aws_secret_access_key=credentials["SecretAccessKey"],
        aws_session_token=credentials["SessionToken"],
        region_name=region
    )

    return customer_session
