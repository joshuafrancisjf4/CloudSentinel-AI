
def scan_unattached_volumes(ec2):
    findings = []
    paginator = ec2.get_paginator("describe_volumes")

    for page in paginator.paginate(
        Filters=[{"Name": "status", "Values": ["available"]}]
    ):
        for volume in page["Volumes"]:
            tags = {
                tag["Key"]: tag["Value"]
                for tag in volume.get("Tags", [])
            }

            findings.append({
                "service": "EBS",
                "resource_id": volume["VolumeId"],
                "finding_type": "unattached_volume",
                "name": tags.get("Name", "Unnamed"),
                "tags": tags,
                "size_gb": volume["Size"],
                "volume_type": volume["VolumeType"],
                "availability_zone": volume["AvailabilityZone"],
                "create_time": volume["CreateTime"].isoformat(),
                "severity": "medium",
                "recommendation": (
                    "Check whether this volume is still required. "
                    "Consider snapshotting or deleting it only after approval."
                )
            })

    return findings
