
from pathlib import Path

from customer_discovery import scan_customer_account

ROLE_ARN = (
    "arn:aws:iam::980417506449:role/CloudSentinelReadOnlyRole"
)

EXTERNAL_ID = Path("customer_external_id.txt").read_text(
    encoding="utf-8"
).strip()

report = scan_customer_account(
    role_arn=ROLE_ARN,
    external_id=EXTERNAL_ID,
    expected_account_id="980417506449"
)


print("\nCLOUDSENTINEL CUSTOMER DISCOVERY REPORT")
print("---------------------------------------")
print("Account:", report["account_id"])
print("Status:", report["scan_status"])
print("Regions discovered:", report["regions_discovered"])
print("Regions scanned:", report["regions_scanned"])
print("Total findings:", report["total_findings"])
print("Failed regions:", len(report["failed_regions"]))
