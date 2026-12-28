
def scan_stopped_instances(ec2):
    findings = []

    paginator = ec2.get_paginator("describe_instances")

    for page in paginator.paginate(
        Filters=[
            {
                "Name": "instance-state-name",
                "Values": ["stopped"]
            }
        ]
    ):
        for reservation in page["Reservations"]:
            for instance in reservation["Instances"]:

                tags = {
                    tag["Key"]: tag["Value"]
                    for tag in instance.get("Tags", [])
                }

                findings.append({
                    "service": "EC2",
                    "resource_id": instance["InstanceId"],
                    "finding_type": "stopped_instance",
                    "name": tags.get("Name", "Unnamed"),
                    "tags": tags,
                    "instance_type": instance["InstanceType"],
                    "availability_zone": instance["Placement"]["AvailabilityZone"],
                    "launch_time": instance["LaunchTime"].isoformat(),
                    "severity": "low",
                    "recommendation": (
                        "Review whether this instance is still required. "
                        "Stopped instances generally do not incur compute "
                        "charges, but attached EBS storage may still incur costs."
                    )
                })

    return findings
