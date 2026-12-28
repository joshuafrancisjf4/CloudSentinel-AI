
import json

from datetime import datetime, timezone
from pathlib import Path

from cost_estimator import enrich_findings_with_cost


def generate_demo_report():

    # Synthetic findings for demonstration purposes.
    sample_findings = [
        {
            "service": "EBS",
            "resource_id": "vol-demo123",
            "finding_type": "unattached_volume",
            "name": "Unused-Database-Volume",
            "tags": {
                "Name": "Unused-Database-Volume",
                "Environment": "Development"
            },
            "size_gb": 100,
            "volume_type": "gp3",
            "availability_zone": "ap-south-1a",
            "region": "ap-south-1",
            "severity": "medium",
            "recommendation": (
                "Review whether this volume is required. "
                "Snapshot or delete only after approval."
            )
        },
        {
            "service": "EC2",
            "resource_id": "eipalloc-demo123",
            "finding_type": "unassociated_elastic_ip",
            "name": "Unused-Public-IP",
            "tags": {
                "Name": "Unused-Public-IP"
            },
            "public_ip": "203.0.113.10",
            "region": "ap-south-1",
            "severity": "medium",
            "recommendation": (
                "Review this unassociated Elastic IP. "
                "Release only after approval."
            )
        },
        {
            "service": "EC2",
            "resource_id": "i-demo123",
            "finding_type": "stopped_instance",
            "name": "Old-Development-Server",
            "tags": {
                "Name": "Old-Development-Server",
                "Environment": "Development"
            },
            "instance_type": "t3.micro",
            "availability_zone": "ap-south-1a",
            "region": "ap-south-1",
            "severity": "low",
            "recommendation": (
                "Review whether the instance is still required. "
                "Attached EBS storage may continue to incur costs."
            )
        }
    ]

    # Illustrative EBS rate for demonstration only.
    # This is not a verified live AWS regional price.
    ebs_rates = {
        ("ap-south-1", "gp3"): 0.08
    }

    findings = enrich_findings_with_cost(
        sample_findings,
        ebs_rates
    )

    priced_findings = [
        item for item in findings
        if item["cost_estimate_status"] == "estimated"
        and item["estimated_monthly_cost_usd"] is not None
    ]

    total_estimated_cost = round(
        sum(
            item["estimated_monthly_cost_usd"]
            for item in priced_findings
        ),
        2
    )

    report = {
        "project": "CloudSentinel AI",
        "report_type": "synthetic_demo",
        "synthetic_data": True,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "scan_status": "demo_completed",
        "regions_scanned": ["ap-south-1"],
        "total_findings": len(findings),
        "findings": findings,
        "cost_summary": {
            "currency": "USD",
            "known_estimated_monthly_cost_usd": total_estimated_cost,
            "priced_findings_count": len(priced_findings),
            "note": (
                "Synthetic demonstration data. "
                "EBS rate is illustrative, not verified live pricing. "
                "These values are not actual AWS billing charges."
            )
        }
    }

    report_dir = Path(__file__).resolve().parent / "reports"
    report_dir.mkdir(exist_ok=True)

    report_path = report_dir / "cloudsentinel_demo_report.json"

    report_path.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print(json.dumps(report, indent=4))
    print(f"\nDemo report saved to: {report_path}")


if __name__ == "__main__":
    generate_demo_report()
