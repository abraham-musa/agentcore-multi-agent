"""Deterministic tools the specialist agents can call. Pure functions: easy to test, no model math."""
from __future__ import annotations

from strands import tool

HOURS_PER_MONTH = 730

# Small, illustrative control map. Not a substitute for a real assessment.
CONTROL_CHECKLISTS: dict[str, list[dict[str, str]]] = {
    "nist-800-53": [
        {"id": "AC-2", "name": "Account management", "aws": "IAM Identity Center, SCPs, no long-lived IAM users"},
        {"id": "AC-6", "name": "Least privilege", "aws": "Scoped IAM policies, permission boundaries, Access Analyzer"},
        {"id": "AU-2", "name": "Event logging", "aws": "Organization CloudTrail, CloudWatch Logs, S3 access logs"},
        {"id": "AU-9", "name": "Protection of audit info", "aws": "Log archive account, S3 Object Lock, KMS"},
        {"id": "CM-2", "name": "Baseline configuration", "aws": "IaC (CDK/CloudFormation), AWS Config rules"},
        {"id": "IA-2", "name": "Identification & authentication", "aws": "MFA everywhere, federation via IdP"},
        {"id": "SC-7", "name": "Boundary protection", "aws": "VPC design, security groups, Network Firewall, WAF"},
        {"id": "SC-8", "name": "Transmission confidentiality", "aws": "TLS 1.2+, ACM, enforce aws:SecureTransport"},
        {"id": "SC-13", "name": "Cryptographic protection", "aws": "KMS CMKs, FIPS endpoints in GovCloud"},
        {"id": "SC-28", "name": "Protection of info at rest", "aws": "Default encryption on S3, EBS, RDS, DynamoDB"},
        {"id": "SI-4", "name": "System monitoring", "aws": "GuardDuty, Security Hub, Inspector, Detective"},
    ],
    "well-architected": [
        {"id": "OPS", "name": "Operational excellence", "aws": "IaC, runbooks, observability, small reversible changes"},
        {"id": "SEC", "name": "Security", "aws": "Identity foundation, traceability, defense in depth, data protection"},
        {"id": "REL", "name": "Reliability", "aws": "Multi-AZ, automated recovery, quotas, backups tested"},
        {"id": "PERF", "name": "Performance efficiency", "aws": "Right service per workload, Graviton, caching"},
        {"id": "COST", "name": "Cost optimization", "aws": "Tagging, budgets, Savings Plans, right-sizing, scale to zero"},
        {"id": "SUS", "name": "Sustainability", "aws": "Managed services, Graviton, efficient storage tiers"},
    ],
}


def monthly_cost_math(hourly_usd: float = 0.0, count: int = 1, fixed_monthly_usd: float = 0.0,
                      hours_per_month: float = HOURS_PER_MONTH) -> dict[str, float]:
    if hourly_usd < 0 or count < 0 or fixed_monthly_usd < 0:
        raise ValueError("inputs must be non-negative")
    monthly = hourly_usd * hours_per_month * count + fixed_monthly_usd
    return {"monthly_usd": round(monthly, 2), "annual_usd": round(monthly * 12, 2)}


@tool
def monthly_cost(hourly_usd: float = 0.0, count: int = 1, fixed_monthly_usd: float = 0.0) -> dict:
    """Compute monthly and annual cost. Use this instead of doing arithmetic yourself.

    Args:
        hourly_usd: On-demand price per hour for one unit (e.g. one instance).
        count: Number of units running all month.
        fixed_monthly_usd: Additional fixed monthly charges (storage, support, etc.).
    """
    return monthly_cost_math(hourly_usd, count, fixed_monthly_usd)


@tool
def control_checklist(framework: str = "nist-800-53") -> list[dict]:
    """Return a control checklist with typical AWS implementations.

    Args:
        framework: One of 'nist-800-53' or 'well-architected'.
    """
    key = framework.lower().strip()
    if key not in CONTROL_CHECKLISTS:
        raise ValueError(f"Unknown framework '{framework}'. Choose from {sorted(CONTROL_CHECKLISTS)}")
    return CONTROL_CHECKLISTS[key]
