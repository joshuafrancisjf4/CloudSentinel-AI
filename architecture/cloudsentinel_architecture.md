
# CloudSentinel AI — Architecture

```mermaid
flowchart TD
    A[CloudSentinel Scanner] --> B[AWS Boto3 SDK]
    B --> C[Discover Enabled AWS Regions]

    C --> D[EC2 Scanner]
    C --> E[EBS Scanner]
    C --> F[Elastic IP Scanner]

    D --> G[Resource Findings]
    E --> G
    F --> G

    G --> H[Cost Estimator]
    H --> I[JSON Report Generator]

    I --> J[Local Reports Directory]

    K[AWS IAM Read-Only Permissions] --> B
```

## Current implementation

- Discovers enabled AWS regions.
- Detects stopped EC2 instances.
- Detects unattached EBS volumes.
- Detects unassociated Elastic IP addresses.
- Adds available cost estimates.
- Generates structured JSON reports.

## Security principles

- Uses AWS IAM permissions for resource discovery.
- Does not perform destructive resource modifications.
- Resource cleanup requires separate human approval and is not implemented.

## Future enhancements

- AI-assisted finding explanations.
- Additional AWS service scanners.
- More comprehensive pricing integration.
- Interactive reporting dashboard.
- Human-approved remediation workflows.
