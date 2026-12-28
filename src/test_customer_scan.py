
from pathlib import Path

from connections.customer_session import assume_customer_role

from scanner.ec2_scanner import scan_stopped_instances
from scanner.ebs_scanner import scan_unattached_volumes
from scanner.eip_scanner import scan_unused_elastic_ips


CUSTOMER_ROLE_ARN = (
    "arn:aws:iam::980417506449:role/CloudSentinelReadOnlyRole"
)

EXTERNAL_ID = Path("customer_external_id.txt").read_text(
    encoding="utf-8"
).strip()


def main():
    print("Connecting to customer AWS account...")

    session = assume_customer_role(
        role_arn=CUSTOMER_ROLE_ARN,
        external_id=EXTERNAL_ID,
        region="ap-south-1"
    )

    ec2 = session.client("ec2")

    print("Connected successfully!")
    print("Starting resource discovery...")

    findings = []

    findings.extend(scan_stopped_instances(ec2))
    findings.extend(scan_unattached_volumes(ec2))
    findings.extend(scan_unused_elastic_ips(ec2))

    print("\nCloudSentinel Discovery Results")
    print("--------------------------------")
    print("Stopped EC2 instances:", sum(
        f["finding_type"] == "stopped_instance" for f in findings
    ))
    print("Unattached EBS volumes:", sum(
        f["finding_type"] == "unattached_volume" for f in findings
    ))
    print("Unused Elastic IPs:", sum(
        f["finding_type"] == "unassociated_elastic_ip" for f in findings
    ))
    print("Total findings:", len(findings))


if __name__ == "__main__":
    main()
