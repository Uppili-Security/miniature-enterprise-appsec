
import argparse
import json
import re
from pathlib import Path


def checkov_resource(finding):
    """Extract the Checkov resource name from its remediation text."""
    text = finding.get("remediation") or ""
    match = re.search(r"Resource:\s*([^\r\n]+)", text)
    return match.group(1).strip() if match else ""


def fingerprint(finding):
    """
    Build a stable identifier for a finding.
    The fingerprint is used only for baseline comparison.
    """
    scanner = finding.get("scanner", "")
    rule_id = finding.get("rule_id", "")
    file_path = finding.get("file", "")

    if scanner == "Semgrep":
        return (
            scanner,
            rule_id,
            file_path,
            str(finding.get("line", "")),
        )

    if scanner == "Checkov":
        return (
            scanner,
            rule_id,
            file_path,
            checkov_resource(finding),
        )

    if scanner == "OWASP ZAP":
        return (
            scanner,
            finding.get("title", ""),
            file_path,
            str(finding.get("line", "")),  # HTTP method in this report
        )

    if scanner == "Trivy Container":
        return (
            scanner,
            finding.get("cve") or rule_id,
            finding.get("package", ""),
            file_path,  # Container image
        )

    # Fallback for other scanners.
    return (
        scanner,
        rule_id,
        finding.get("title", ""),
        file_path,
        str(finding.get("line", "")),
    )


def load_report(path):
    with open(path, "r", encoding="utf-8") as file:
        report = json.load(file)

    findings = report.get("findings", [])
    if not isinstance(findings, list):
        raise ValueError(f"'findings' must be a list in {path}")

    return findings


def compare_findings(baseline_findings, current_findings):
    baseline_by_key = {
        fingerprint(finding): finding
        for finding in baseline_findings
    }

    current_by_key = {
        fingerprint(finding): finding
        for finding in current_findings
    }

    baseline_keys = set(baseline_by_key)
    current_keys = set(current_by_key)

    new_keys = current_keys - baseline_keys
    existing_keys = current_keys & baseline_keys
    resolved_keys = baseline_keys - current_keys

    return {
        "summary": {
            "baseline_findings": len(baseline_keys),
            "current_findings": len(current_keys),
            "new_findings": len(new_keys),
            "existing_findings": len(existing_keys),
            "resolved_findings": len(resolved_keys),
        },
        "findings": [
            current_by_key[key]
            for key in sorted(new_keys, key=str)
        ],
        "existing_findings": [
            current_by_key[key]
            for key in sorted(existing_keys, key=str)
        ],
        "resolved_findings": [
            baseline_by_key[key]
            for key in sorted(resolved_keys, key=str)
        ],
    }


def main():
    parser = argparse.ArgumentParser(
        description="Compare current security findings against a baseline."
    )
    parser.add_argument("--baseline", required=True)
    parser.add_argument("--current", required=True)
    parser.add_argument(
        "--output",
        default="security-reporting/new-findings.json",
    )
    args = parser.parse_args()

    baseline = load_report(args.baseline)
    current = load_report(args.current)

    result = compare_findings(baseline, current)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(result, file, indent=2)

    print("Baseline comparison completed.")
    for key, value in result["summary"].items():
        print(f"{key}: {value}")

    print(f"Output: {output_path}")


if __name__ == "__main__":
    main()
