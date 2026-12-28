
import sys
from pathlib import Path

import pytest

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from connections.cloudformation_generator import (
    generate_cloudformation_template
)


BACKEND_ROLE_ARN = (
    "arn:aws:iam::111111111111:role/CloudSentinelBackendRole"
)

EXTERNAL_ID = "CS-DEMO-123456789"


def test_template_contains_iam_role():
    template = generate_cloudformation_template(
        BACKEND_ROLE_ARN,
        EXTERNAL_ID
    )

    assert "CloudSentinelReadOnlyRole" in template["Resources"]


def test_trust_policy_contains_backend_role():
    template = generate_cloudformation_template(
        BACKEND_ROLE_ARN,
        EXTERNAL_ID
    )

    role = template["Resources"]["CloudSentinelReadOnlyRole"]

    trust_policy = role["Properties"]["AssumeRolePolicyDocument"]

    assert (
        trust_policy["Statement"][0]["Principal"]["AWS"]
        == BACKEND_ROLE_ARN
    )


def test_trust_policy_requires_external_id():
    template = generate_cloudformation_template(
        BACKEND_ROLE_ARN,
        EXTERNAL_ID
    )

    role = template["Resources"]["CloudSentinelReadOnlyRole"]

    trust_policy = role["Properties"]["AssumeRolePolicyDocument"]

    assert (
        trust_policy["Statement"][0]["Condition"]
        ["StringEquals"]["sts:ExternalId"]
        == {"Ref": "ExternalId"}
    )


def test_permissions_are_read_only_discovery_actions():
    template = generate_cloudformation_template(
        BACKEND_ROLE_ARN,
        EXTERNAL_ID
    )

    role = template["Resources"]["CloudSentinelReadOnlyRole"]

    actions = (
        role["Properties"]["Policies"][0]
        ["PolicyDocument"]["Statement"][0]["Action"]
    )

    assert "ec2:DescribeInstances" in actions
    assert "ec2:DescribeVolumes" in actions
    assert "ec2:DescribeAddresses" in actions
    assert "ec2:DescribeRegions" in actions

    assert not any(
        action.startswith("ec2:Delete")
        or action.startswith("ec2:Terminate")
        for action in actions
    )


def test_invalid_backend_arn_is_rejected():
    with pytest.raises(ValueError):
        generate_cloudformation_template(
            "invalid-arn",
            EXTERNAL_ID
        )


def test_invalid_external_id_is_rejected():
    with pytest.raises(ValueError):
        generate_cloudformation_template(
            BACKEND_ROLE_ARN,
            "INVALID-ID"
        )
