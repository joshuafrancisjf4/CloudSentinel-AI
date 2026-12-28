
from pathlib import Path

import boto3
from botocore.exceptions import ClientError, BotoCoreError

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
        external_id=EXTERNAL_ID
    )

    print("Customer connection successful!")

    # Discover regions accessible to this customer account.
    ec2 = session.client("ec2", region_name="ap-south-1")

    regions_response = ec2.describe_regions(
        AllRegions=False
    )

    regions = [
        region["RegionName"]
        for region in regions_response["Regions"]
    ]

    print(f"\nEnabled regions found: {len(regions)}")

    all_findings = []
    failed_regions = []

    for region in regions:
        print(f"\nScanning region: {region}")

        try:
            regional_ec2 = session.client(
                "ec2",
                region_name=region
            )

            findings = []
            findings.extend(scan_stopped_instances(regional_ec2))
            findings.extend(scan_unattached_volumes(regional_ec2))
            findings.extend(scan_unused_elastic_ips(regional_ec2))

            for finding in findings:
                finding["region"] = region

            all_findings.extend(findings)

            print(f"Findings: {len(findings)}")

        except (ClientError, BotoCoreError) as error:
            print(f"Region scan failed: {region}")
            print(f"Reason: {error}")
            failed_regions.append(region)

    print("\n========== CLOUDSENTINEL REPORT ==========")
    print("Regions discovered:", len(regions))
    print("Regions failed:", len(failed_regions))
    print("Total findings:", len(all_findings))

    print(
        "Stopped EC2 instances:",
        sum(f["finding_type"] == "stopped_instance"
            for f in all_findings)
    )

    print(
        "Unattached EBS volumes:",
        sum(f["finding_type"] == "unattached_volume"
            for f in all_findings)
    )

    print(
        "Unused Elastic IPs:",
        sum(f["finding_type"] == "unassociated_elastic_ip"
            for f in all_findings)
    )

    if failed_regions:
        print("Failed regions:", failed_regions)


if __name__ == "__main__":
    main()
