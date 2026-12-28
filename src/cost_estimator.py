
HOURS_PER_MONTH = 730

# AWS public IPv4 address reference rate.
# Verify applicable exceptions and regional billing before production use.
PUBLIC_IPV4_HOURLY_RATE = 0.005


def estimate_monthly_cost(
    finding,
    ebs_rates_per_gb_month=None
):
    """
    Add an estimated monthly cost to a CloudSentinel finding.

    EBS rates must be supplied by region and volume type.
    Estimates are not actual AWS billed charges.
    """

    ebs_rates_per_gb_month = ebs_rates_per_gb_month or {}

    finding_type = finding.get("finding_type")

    result = {
        "estimated_monthly_cost_usd": None,
        "cost_estimate_status": "unavailable",
        "cost_estimate_note": (
            "A reliable rate was not available for this resource."
        )
    }

    if finding_type == "unattached_volume":
        availability_zone = finding.get("availability_zone", "")

        # Convert ap-south-1a to ap-south-1.
        region = availability_zone[:-1] if availability_zone else ""

        volume_type = finding.get("volume_type")
        size_gb = finding.get("size_gb", 0)

        rate_key = (region, volume_type)
        rate = ebs_rates_per_gb_month.get(rate_key)

        if rate is not None:
            result["estimated_monthly_cost_usd"] = round(
                size_gb * rate, 2
            )
            result["cost_estimate_status"] = "estimated"
            result["cost_estimate_note"] = (
                "Estimated EBS storage cost using the configured "
                "regional rate. Actual billing may vary."
            )

    elif finding_type == "unassociated_elastic_ip":
        monthly_cost = PUBLIC_IPV4_HOURLY_RATE * HOURS_PER_MONTH

        result["estimated_monthly_cost_usd"] = round(
            monthly_cost, 2
        )
        result["cost_estimate_status"] = "estimated"
        result["cost_estimate_note"] = (
            "Reference estimate based on the public IPv4 hourly rate. "
            "Actual charges may vary by address and billing conditions."
        )

    elif finding_type == "stopped_instance":
        result["estimated_monthly_cost_usd"] = 0.0
        result["cost_estimate_status"] = "partial"
        result["cost_estimate_note"] = (
            "Stopped EC2 instances generally have no compute charge. "
            "Attached EBS storage and other associated resources "
            "may still incur charges."
        )

    return result


def enrich_findings_with_cost(
    findings,
    ebs_rates_per_gb_month=None
):
    enriched_findings = []

    for finding in findings:
        enriched = finding.copy()

        estimate = estimate_monthly_cost(
            finding,
            ebs_rates_per_gb_month
        )

        enriched.update(estimate)
        enriched_findings.append(enriched)

    return enriched_findings
