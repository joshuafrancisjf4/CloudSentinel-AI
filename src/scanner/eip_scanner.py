
def scan_unused_elastic_ips(ec2):
    findings = []

    response = ec2.describe_addresses()

    for address in response.get("Addresses", []):
        if not address.get("AssociationId"):

            tags = {
                tag["Key"]: tag["Value"]
                for tag in address.get("Tags", [])
            }

            findings.append({
                "service": "EC2",
                "resource_id": (
                    address.get("AllocationId")
                    or address["PublicIp"]
                ),
                "finding_type": "unassociated_elastic_ip",
                "name": tags.get("Name", "Unnamed"),
                "tags": tags,
                "public_ip": address["PublicIp"],
                "allocation_id": address.get("AllocationId"),
                "domain": address.get("Domain", "unknown"),
                "network_border_group": address.get(
                    "NetworkBorderGroup", "unknown"
                ),
                "severity": "medium",
                "recommendation": (
                    "Review this unassociated Elastic IP. "
                    "AWS may charge for public IPv4 addresses, "
                    "including unassociated addresses. Release it "
                    "only after approval."
                )
            })

    return findings
