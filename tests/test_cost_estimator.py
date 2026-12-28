
from src.cost_estimator import (
    estimate_monthly_cost,
    enrich_findings_with_cost
)


def test_unattached_ebs_cost_estimate():
    finding = {
        "finding_type": "unattached_volume",
        "availability_zone": "ap-south-1a",
        "volume_type": "gp3",
        "size_gb": 20
    }

    rates = {
        ("ap-south-1", "gp3"): 0.08
    }

    result = estimate_monthly_cost(finding, rates)

    assert result["estimated_monthly_cost_usd"] == 1.60
    assert result["cost_estimate_status"] == "estimated"


def test_unassociated_elastic_ip_cost_estimate():
    finding = {
        "finding_type": "unassociated_elastic_ip"
    }

    result = estimate_monthly_cost(finding)

    assert result["estimated_monthly_cost_usd"] == 3.65
    assert result["cost_estimate_status"] == "estimated"


def test_stopped_instance_compute_cost():
    finding = {
        "finding_type": "stopped_instance"
    }

    result = estimate_monthly_cost(finding)

    assert result["estimated_monthly_cost_usd"] == 0.0
    assert result["cost_estimate_status"] == "partial"


def test_unknown_ebs_rate():
    finding = {
        "finding_type": "unattached_volume",
        "availability_zone": "ap-south-1a",
        "volume_type": "gp3",
        "size_gb": 20
    }

    result = estimate_monthly_cost(finding)

    assert result["estimated_monthly_cost_usd"] is None
    assert result["cost_estimate_status"] == "unavailable"


def test_enrich_findings():
    findings = [
        {"finding_type": "unassociated_elastic_ip"}
    ]

    results = enrich_findings_with_cost(findings)

    assert len(results) == 1
    assert results[0]["estimated_monthly_cost_usd"] == 3.65
