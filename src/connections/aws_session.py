
import boto3


BACKEND_ROLE_ARN = (
    "arn:aws:iam::980417506449:role/CloudSentinelBackendRole"
)


def get_backend_session():
    """
    Assume the CloudSentinel backend IAM role
    and return a boto3 session using temporary credentials.
    """

    sts = boto3.client("sts")

    response = sts.assume_role(
        RoleArn=BACKEND_ROLE_ARN,
        RoleSessionName="CloudSentinelBackendSession"
    )

    credentials = response["Credentials"]

    session = boto3.Session(
        aws_access_key_id=credentials["AccessKeyId"],
        aws_secret_access_key=credentials["SecretAccessKey"],
        aws_session_token=credentials["SessionToken"]
    )

    return session
