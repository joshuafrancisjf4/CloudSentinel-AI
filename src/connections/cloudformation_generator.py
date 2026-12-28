
import yaml


def generate_cloudformation_template(
    backend_role_arn,
    external_id
):
    """
    Generate a customer-side IAM role template.

    The backend role ARN must belong to the
    dedicated CloudSentinel backend AWS identity.
    """

    if not backend_role_arn.startswith("arn:aws:iam::"):
        raise ValueError("Invalid backend IAM role ARN.")

    if ":role/" not in backend_role_arn:
        raise ValueError("Backend ARN must identify an IAM role.")

    if not external_id.startswith("CS-"):
        raise ValueError("Invalid CloudSentinel External ID.")

    template = {
        "AWSTemplateFormatVersion": "2010-09-09",
        "Description": (
            "CloudSentinel AI cross-account read-only "
            "resource discovery role."
        ),
        "Parameters": {
            "ExternalId": {
    "Type": "String",
    "NoEcho": True,
    "Description": "Unique CloudSentinel connection External ID."
}
        },
        "Resources": {
            "CloudSentinelReadOnlyRole": {
                "Type": "AWS::IAM::Role",
                "Properties": {
                    "RoleName": "CloudSentinelReadOnlyRole",
                    "AssumeRolePolicyDocument": {
                        "Version": "2012-10-17",
                        "Statement": [
                            {
                                "Effect": "Allow",
                                "Principal": {
                                    "AWS": backend_role_arn
                                },
                                "Action": "sts:AssumeRole",
                                "Condition": {
                                    "StringEquals": {
                                        "sts:ExternalId": {
                                            "Ref": "ExternalId"
                                        }
                                    }
                                }
                            }
                        ]
                    },
                    "Policies": [
                        {
                            "PolicyName": "CloudSentinelDiscoveryReadOnly",
                            "PolicyDocument": {
                                "Version": "2012-10-17",
                                "Statement": [
                                    {
                                        "Effect": "Allow",
                                        "Action": [
                                            "ec2:DescribeRegions",
                                            "ec2:DescribeInstances",
                                            "ec2:DescribeVolumes",
                                            "ec2:DescribeAddresses"
                                        ],
                                        "Resource": "*"
                                    }
                                ]
                            }
                        }
                    ]
                }
            }
        },
        "Outputs": {
            "CloudSentinelRoleArn": {
                "Description": "CloudSentinel customer role ARN.",
                "Value": {
                    "Fn::GetAtt": [
                        "CloudSentinelReadOnlyRole",
                        "Arn"
                    ]
                }
            }
        }
    }

    return template
