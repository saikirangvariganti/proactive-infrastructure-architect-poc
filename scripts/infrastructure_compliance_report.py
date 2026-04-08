#!/usr/bin/env python3
"""
AWS Security Hub + Config compliance aggregation report.

Fetches compliance findings from AWS Security Hub and Config, aggregates
by control/rule, and outputs a CSV/JSON report for infrastructure governance.

Usage:
    python scripts/infrastructure_compliance_report.py --output report.csv
    python scripts/infrastructure_compliance_report.py --demo
"""

import argparse
import csv
import json
import os
import sys
from datetime import datetime

try:
    import boto3
    BOTO3_AVAILABLE = True
except ImportError:
    BOTO3_AVAILABLE = False

# Demo data for CI/offline mode
DEMO_FINDINGS = [
    {
        "source": "SecurityHub",
        "control_id": "CIS.1.4",
        "title": "Ensure no root account access key exists",
        "severity": "HIGH",
        "status": "PASSED",
        "resource_type": "AwsAccount",
        "resource_id": "123456789012",
    },
    {
        "source": "SecurityHub",
        "control_id": "CIS.2.1",
        "title": "Ensure CloudTrail is enabled in all regions",
        "severity": "HIGH",
        "status": "FAILED",
        "resource_type": "AwsAccount",
        "resource_id": "123456789012",
    },
    {
        "source": "Config",
        "control_id": "s3-bucket-public-read-prohibited",
        "title": "S3 bucket public read access is prohibited",
        "severity": "CRITICAL",
        "status": "COMPLIANT",
        "resource_type": "AWS::S3::Bucket",
        "resource_id": "my-app-data-bucket",
    },
    {
        "source": "Config",
        "control_id": "encrypted-volumes",
        "title": "EBS volumes should be encrypted",
        "severity": "MEDIUM",
        "status": "NON_COMPLIANT",
        "resource_type": "AWS::EC2::Volume",
        "resource_id": "vol-0a1b2c3d4e5f",
    },
    {
        "source": "SecurityHub",
        "control_id": "CIS.4.1",
        "title": "Ensure no security groups allow unrestricted SSH access",
        "severity": "HIGH",
        "status": "PASSED",
        "resource_type": "AwsEc2SecurityGroup",
        "resource_id": "sg-0a1b2c3d4e5f",
    },
]


def get_security_hub_findings(session) -> list:
    """Fetch active findings from AWS Security Hub."""
    client = session.client("securityhub")
    findings = []

    paginator = client.get_paginator("get_findings")
    for page in paginator.paginate(
        Filters={
            "RecordState": [{"Value": "ACTIVE", "Comparison": "EQUALS"}],
            "WorkflowStatus": [{"Value": "NEW", "Comparison": "EQUALS"}],
        },
        MaxResults=100,
    ):
        for f in page["Findings"]:
            findings.append({
                "source": "SecurityHub",
                "control_id": f.get("ProductFields", {}).get("ControlId", "UNKNOWN"),
                "title": f.get("Title", ""),
                "severity": f.get("Severity", {}).get("Label", "UNKNOWN"),
                "status": f.get("Compliance", {}).get("Status", "UNKNOWN"),
                "resource_type": (f.get("Resources") or [{}])[0].get("Type", ""),
                "resource_id": (f.get("Resources") or [{}])[0].get("Id", ""),
            })

    return findings


def get_config_findings(session) -> list:
    """Fetch non-compliant resources from AWS Config."""
    client = session.client("config")
    findings = []

    paginator = client.get_paginator("describe_compliance_by_config_rule")
    for page in paginator.paginate(ComplianceTypes=["NON_COMPLIANT", "COMPLIANT"]):
        for rule in page["ComplianceByConfigRules"]:
            rule_name = rule["ConfigRuleName"]
            compliance_type = rule["Compliance"]["ComplianceType"]

            findings.append({
                "source": "Config",
                "control_id": rule_name,
                "title": rule_name.replace("-", " ").title(),
                "severity": "MEDIUM",
                "status": compliance_type,
                "resource_type": "AWSConfigRule",
                "resource_id": rule_name,
            })

    return findings


def generate_report(findings: list, output_path: str, fmt: str = "csv") -> None:
    """Write findings to CSV or JSON report."""
    timestamp = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

    passed = [f for f in findings if f["status"] in ("PASSED", "COMPLIANT")]
    failed = [f for f in findings if f["status"] in ("FAILED", "NON_COMPLIANT")]

    summary = {
        "generated_at": timestamp,
        "total": len(findings),
        "passed": len(passed),
        "failed": len(failed),
        "compliance_pct": round(len(passed) / len(findings) * 100, 1) if findings else 0,
    }

    if fmt == "json":
        report = {"summary": summary, "findings": findings}
        with open(output_path, "w") as f:
            json.dump(report, f, indent=2)
    else:
        with open(output_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=[
                "source", "control_id", "title", "severity",
                "status", "resource_type", "resource_id",
            ])
            writer.writeheader()
            writer.writerows(findings)

    print(f"Report saved: {output_path}")
    print(f"Summary: {summary['total']} controls — {summary['passed']} passed, "
          f"{summary['failed']} failed ({summary['compliance_pct']}% compliant)")

    if failed:
        print(f"\nFailed controls ({len(failed)}):")
        for f in failed:
            print(f"  [{f['severity']}] {f['control_id']}: {f['title']}")


def main() -> None:
    parser = argparse.ArgumentParser(description="AWS infrastructure compliance report")
    parser.add_argument("--output", default="compliance_report.csv", help="Output file path")
    parser.add_argument("--format", choices=["csv", "json"], default="csv", help="Output format")
    parser.add_argument("--demo", action="store_true", help="Run with demo data (no AWS)")
    parser.add_argument("--region", default="eu-west-2", help="AWS region")
    args = parser.parse_args()

    if args.demo or not BOTO3_AVAILABLE:
        if not BOTO3_AVAILABLE:
            print("[compliance_report] boto3 not installed — using demo data", file=sys.stderr)
        findings = DEMO_FINDINGS
    else:
        session = boto3.Session(region_name=args.region)
        print("Fetching Security Hub findings...")
        findings = get_security_hub_findings(session)
        print("Fetching Config compliance...")
        findings.extend(get_config_findings(session))

    generate_report(findings, args.output, args.format)

    failed_count = sum(1 for f in findings if f["status"] in ("FAILED", "NON_COMPLIANT"))
    critical_failed = sum(
        1 for f in findings
        if f["status"] in ("FAILED", "NON_COMPLIANT") and f["severity"] in ("CRITICAL", "HIGH")
    )
    if critical_failed > 0:
        print(f"\nWARNING: {critical_failed} CRITICAL/HIGH controls are non-compliant", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
