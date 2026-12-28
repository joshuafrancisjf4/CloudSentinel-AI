
# CloudSentinel AI

### AWS Cloud Waste Detection and FinOps Intelligence Platform

CloudSentinel AI is a Python-based AWS cloud resource discovery and cost intelligence prototype designed to identify potentially wasteful cloud resources across multiple enabled AWS regions.

It uses AWS Boto3 to discover resources, detect potential waste, enrich findings with metadata, and generate structured JSON reports with estimated monthly costs.

## Key Features

- Multi-region AWS resource discovery.
- Detection of stopped EC2 instances.
- Detection of unattached EBS volumes.
- Detection of unassociated Elastic IP addresses.
- Resource metadata and tag extraction.
- Configurable monthly cost estimation.
- JSON-based scan reports.
- Unit testing using Pytest.
- Read-only AWS resource discovery.

## Architecture

```mermaid
flowchart TD
    A[AWS Account] --> B[Boto3 Resource Discovery]
    B --> C[Enabled Region Discovery]
    C --> D[EC2 Scanner]
    C --> E[EBS Scanner]
    C --> F[Elastic IP Scanner]
    D --> G[Finding Aggregation]
    E --> G
    F --> G
    G --> H[Cost Estimator]
    H --> I[JSON Report Generator]
    I --> J[CloudSentinel Reports]
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Application development |
| AWS Boto3 | AWS API integration |
| Amazon EC2 | Resource discovery |
| Amazon EBS | Storage discovery |
| AWS IAM | Least-privilege access |
| Pytest | Unit testing |
| JSON | Report generation |
| Git / GitHub | Version control |

## Project Structure

```text
cloudsentinel/
│
├── src/
│   ├── lambda_function.py
│   ├── cost_estimator.py
│   ├── generate_demo_report.py
│   │
│   ├── scanner/
│   │   ├── __init__.py
│   │   ├── ec2_scanner.py
│   │   ├── ebs_scanner.py
│   │   └── eip_scanner.py
│   │
│   └── reports/
│       ├── cloudsentinel_demo_report.json
│       └── scan_*.json
│
├── tests/
│   ├── test_scanner.py
│   └── test_cost_estimator.py
│
├── docs/
├── architecture/
├── README.md
└── requirements.txt
```

## Detected Resource Categories

| Resource | Detection |
|---|---|
| EC2 | Stopped instances |
| EBS | Unattached volumes |
| Elastic IP | Unassociated public IPv4 addresses |

## Cost Intelligence

CloudSentinel includes an initial cost estimation module.

- EBS: Estimates storage costs using configurable regional rates.
- Elastic IP: Uses a reference public IPv4 hourly rate.
- Stopped EC2: Separates compute costs from potentially ongoing storage costs.

Cost estimates are indicative and are not actual AWS billing data. EBS rates require regional configuration.

## Demonstration Results

The project includes a synthetic demonstration report containing:

| Metric | Result |
|---|---:|
| Sample findings | 3 |
| Unattached EBS volumes | 1 |
| Unassociated Elastic IPs | 1 |
| Stopped EC2 instances | 1 |
| Illustrative monthly estimate | $11.65 |

The demonstration data is synthetic and does not represent actual AWS resources or savings.

## Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/cloudsentinel.git
cd cloudsentinel
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Configure AWS CLI credentials using an IAM identity with the required read-only EC2 permissions.

Never commit AWS access keys or secret credentials.

## Run the Project

From the `src` directory:

```powershell
python .\lambda_function.py
```

Generate the synthetic demonstration report:

```powershell
python .\generate_demo_report.py
```

## Run Tests

From the project root:

```powershell
python -m pytest tests/ -v
```

Current test status: 8 tests passed.

## Security

- Uses read-only AWS discovery permissions.
- Does not automatically delete or modify AWS resources.
- Does not store AWS credentials in source code.
- Destructive remediation is outside the current implementation.

## Current Limitations

- Initial resource coverage is limited to EC2, EBS and Elastic IPs.
- Cost estimation uses configurable/reference rates rather than actual billing data.
- No production dashboard or AI agent integration yet.
- Unit tests use mocked AWS responses.

## Future Enhancements

- AWS Pricing API integration.
- AWS Cost Explorer integration.
- Intelligent recommendations and anomaly detection.
- Interactive FinOps dashboard.
- AWS Lambda deployment.
- Multi-cloud support for Azure and Google Cloud.
- Human-approved remediation workflows.

## Project Status

**Working AWS multi-region discovery and cost estimation prototype.**

Developed as a cloud FinOps and resource optimization project.
