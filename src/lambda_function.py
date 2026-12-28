
import boto3
import json

from datetime import datetime, timezone
from pathlib import Path
from botocore.exceptions import ClientError, BotoCoreError

from scanner.ec2_scanner import scan_stopped_instances
from scanner.ebs_scanner import scan_unattached_volumes
from scanner.eip_scanner import scan_unused_elastic_ips

from cost_estimator import enrich_findings_with_cost


def get_enabled_regions():
    ec2 = boto3.client("ec2", region_name="ap-south-1")

    response = ec2.describe_regions(AllRegions=False)

    return sorted([
        item["RegionName"]
        for item in response["Regions"]
    ])


def scan_region(region):
    print(f"Scanning region: {region}")

    ec2 = boto3.client("ec2", region_name=region)

    findings = []

    scanners = [
        scan_stopped_instances,
        scan_unattached_volumes,
        scan_unused_elastic_ips
    ]

    for scanner in scanners:
        results = scanner(ec2)

        for finding in results:
            finding["region"] = region
            findings.append(finding)

    return findings


def lambda_handler(event=None, context=None):

    scan_time = datetime.now(timezone.utc).isoformat()

    report = {
        "project": "CloudSentinel AI",
        "scan_time": scan_time,
        "scan_status": "completed",
        "regions_scanned": [],
        "total_findings": 0,
        "findings": [],
        "region_errors": [],
        "cost_summary": {
            "currency": "USD",
            "known_estimated_monthly_cost_usd": 0.0,
            "priced_findings_count": 0,
            "note": (
                "Known estimates only. This is not actual AWS billing data. "
                "Unpriced resources are excluded from the total."
            )
        }
    }

    try:
        regions = get_enabled_regions()

    except (ClientError, BotoCoreError) as error:
        report["scan_status"] = "failed"
        report["region_discovery_error"] = str(error)
        regions = []

    for region in regions:
        try:
            findings = scan_region(region)

            report["regions_scanned"].append(region)
            report["findings"].extend(findings)

        except (ClientError, BotoCoreError) as error:
            report["region_errors"].append({
                "region": region,
                "error": str(error)
            })

    # Add cost estimates to every finding.
    report["findings"] = enrich_findings_with_cost(
        report["findings"]
    )

    report["total_findings"] = len(report["findings"])

    # Sum only findings with an actual numeric estimate
    # and status "estimated".
    priced_findings = [
        finding
        for finding in report["findings"]
        if finding.get("cost_estimate_status") == "estimated"
        and finding.get("estimated_monthly_cost_usd") is not None
    ]

    report["cost_summary"]["known_estimated_monthly_cost_usd"] = round(
        sum(
            finding["estimated_monthly_cost_usd"]
            for finding in priced_findings
        ),
        2
    )

    report["cost_summary"]["priced_findings_count"] = len(
        priced_findings
    )

    if report["region_errors"]:
        report["scan_status"] = "partial"

    # Save JSON report.
    report_dir = Path("reports")
    report_dir.mkdir(exist_ok=True)

    filename = datetime.now(timezone.utc).strftime(
        "scan_%Y%m%d_%H%M%S.json"
    )

    report_path = report_dir / filename

    report_path.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print(json.dumps(report, indent=4))
    print(f"\nReport saved to: {report_path}")

    return report


if __name__ == "__main__":
    lambda_handler()
