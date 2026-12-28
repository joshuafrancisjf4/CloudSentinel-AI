
from datetime import datetime, timezone

from botocore.exceptions import ClientError, BotoCoreError

from connections.customer_session import assume_customer_role

from scanner.ec2_scanner import scan_stopped_instances
from scanner.ebs_scanner import scan_unattached_volumes
from scanner.eip_scanner import scan_unused_elastic_ips


def scan_customer_account(role_arn, external_id, expected_account_id):
        # Validate the requested AWS role ARN.
    arn_parts = role_arn.split(":")

    if (
        len(arn_parts) != 6
        or arn_parts[0] != "arn"
        or arn_parts[2] != "iam"
        or arn_parts[4] != expected_account_id
        or not arn_parts[5].startswith("role/")
    ):
        raise ValueError("Customer role ARN does not match registered account.")

    session = assume_customer_role(
        role_arn=role_arn,
        external_id=external_id
    )

    identity = session.client("sts").get_caller_identity()
    account_id = identity["Account"]
        # Verify the actual AWS account returned by STS.
    if account_id != expected_account_id:
        raise ValueError(
            "AWS account identity verification failed."
        )

    discovery_ec2 = session.client(
        "ec2",
        region_name="ap-south-1"
    )

    regions_response = discovery_ec2.describe_regions(
        AllRegions=False
    )

    regions = [
        item["RegionName"]
        for item in regions_response["Regions"]
    ]

    all_findings = []
    failed_regions = []

    for region in regions:
        try:
            ec2 = session.client("ec2", region_name=region)

            regional_findings = []

            regional_findings.extend(
                scan_stopped_instances(ec2)
            )
            regional_findings.extend(
                scan_unattached_volumes(ec2)
            )
            regional_findings.extend(
                scan_unused_elastic_ips(ec2)
            )

            for finding in regional_findings:
                finding["region"] = region
                finding["account_id"] = account_id

            all_findings.extend(regional_findings)

        except (ClientError, BotoCoreError) as error:
            failed_regions.append({
                "region": region,
                "error": str(error)
            })

    return {
        "account_id": account_id,
        "scan_status": (
            "completed" if not failed_regions else "partial"
        ),
        "scan_time": datetime.now(timezone.utc).isoformat(),
        "regions_discovered": len(regions),
        "regions_scanned": len(regions) - len(failed_regions),
        "failed_regions": failed_regions,
        "total_findings": len(all_findings),
        "findings": all_findings
    }
