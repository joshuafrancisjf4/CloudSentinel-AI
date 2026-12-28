
from unittest.mock import Mock
from datetime import datetime, timezone

from src.scanner.ec2_scanner import scan_stopped_instances
from src.scanner.ebs_scanner import scan_unattached_volumes
from src.scanner.eip_scanner import scan_unused_elastic_ips


def test_stopped_instance_detection():
    ec2 = Mock()

    ec2.get_paginator.return_value.paginate.return_value = [{
        "Reservations": [{
            "Instances": [{
                "InstanceId": "i-test123",
                "InstanceType": "t3.micro",
                "Placement": {
                    "AvailabilityZone": "ap-south-1a"
                },
                "LaunchTime": datetime(
                    2026, 1, 1, tzinfo=timezone.utc
                ),
                "Tags": [
                    {"Key": "Name", "Value": "Test-Server"},
                    {"Key": "Environment", "Value": "Development"}
                ]
            }]
        }]
    }]

    findings = scan_stopped_instances(ec2)

    assert len(findings) == 1
    assert findings[0]["resource_id"] == "i-test123"
    assert findings[0]["name"] == "Test-Server"
    assert findings[0]["tags"]["Environment"] == "Development"
    assert findings[0]["instance_type"] == "t3.micro"
    assert findings[0]["launch_time"].startswith("2026-01-01")


def test_unattached_volume_detection():
    ec2 = Mock()

    ec2.get_paginator.return_value.paginate.return_value = [{
        "Volumes": [{
            "VolumeId": "vol-test123",
            "Size": 20,
            "VolumeType": "gp3",
            "AvailabilityZone": "ap-south-1a",
            "CreateTime": datetime(
                2026, 1, 1, tzinfo=timezone.utc
            ),
            "Tags": [
                {"Key": "Name", "Value": "Unused-Data"}
            ]
        }]
    }]

    findings = scan_unattached_volumes(ec2)

    assert len(findings) == 1
    assert findings[0]["resource_id"] == "vol-test123"
    assert findings[0]["name"] == "Unused-Data"
    assert findings[0]["tags"]["Name"] == "Unused-Data"
    assert findings[0]["size_gb"] == 20
    assert findings[0]["create_time"].startswith("2026-01-01")



def test_unused_elastic_ip_detection():
    ec2 = Mock()

    ec2.describe_addresses.return_value = {
        "Addresses": [{
            "AllocationId": "eipalloc-test123",
            "PublicIp": "203.0.113.10",
            "Domain": "vpc",
            "NetworkBorderGroup": "ap-south-1",
            "Tags": [
                {"Key": "Name", "Value": "Unused-IP"}
            ]
        }]
    }

    findings = scan_unused_elastic_ips(ec2)

    assert len(findings) == 1
    assert findings[0]["resource_id"] == "eipalloc-test123"
    assert findings[0]["public_ip"] == "203.0.113.10"
    assert findings[0]["name"] == "Unused-IP"
    assert findings[0]["tags"]["Name"] == "Unused-IP"
    assert findings[0]["domain"] == "vpc"

