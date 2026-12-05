# Miniature Enterprise AppSec

A hands-on application security project that demonstrates how to integrate security tools, automate vulnerability management, and provide security feedback through a GitHub Actions pipeline.

This project is designed for people who want to **learn Application Security (AppSec) through practical examples**. It brings together open-source security tools, automated reporting, security quality gates, baseline comparison, and AI-assisted security reviews.

Rather than simply running individual security scanners, the project demonstrates how different security activities can work together as part of a development workflow.

---

## What is this project about?

Application security is not just about finding vulnerabilities. It is also about understanding security findings, prioritising risks, helping developers fix issues, and preventing vulnerabilities from reaching production.

This project demonstrates a simplified enterprise-style AppSec workflow.

It includes:

- Static Application Security Testing (SAST)
- Software Composition Analysis (SCA)
- Dynamic Application Security Testing (DAST)
- Infrastructure as Code (IaC) security scanning
- Container vulnerability scanning
- Secret detection
- Security findings consolidation and reporting
- Security quality gates
- Baseline-aware vulnerability comparison
- GitHub Code Scanning integration
- Automated pull request security feedback
- AI-assisted security review using Google Gemini and n8n

The Django application also contains intentionally vulnerable examples that can be used to understand how security scanners identify common application security issues.

## Architecture

The following diagram provides a high-level overview of the project and its security pipeline.

![Miniature Enterprise AppSec Pipeline Architecture](Miniature%20Enterprise%20AppSec%20Pipeline.png)

## Security tools used

The project uses a combination of open-source tools to cover different areas of application security.

| Tool | Security Area | Purpose |
|---|---|---|
| Semgrep | SAST | Identifies potentially insecure code patterns. |
| Trivy | SCA | Identifies vulnerabilities in application dependencies. |
| Checkov | IaC Security | Scans infrastructure configuration for security misconfigurations. |
| OWASP ZAP | DAST | Tests the running application for common web security issues. |
| Gitleaks | Secret Detection | Detects accidentally committed secrets and credentials. |
| Trivy | Container Security | Identifies vulnerabilities in container images. |
| Python | Security Reporting | Consolidates, deduplicates, compares, and reports security findings. |
| GitHub Actions | CI/CD | Automates the security pipeline. |
| n8n | Workflow Automation | Connects the pipeline with AI review and GitHub pull request feedback. |
| Google Gemini | AI-assisted Review | Analyses new security findings and provides explanations and remediation guidance. |
| GitHub API | PR Integration | Creates or updates security feedback on pull requests. |

## How does the pipeline work?

The pipeline runs automatically when code is pushed to the `main` branch or when a pull request targets `main`.

The workflow consists of several stages.

### 1. Automated security scanning

Multiple security tools scan the application and its supporting infrastructure.

Each tool focuses on a different area:

- **Semgrep:** Identifies insecure coding patterns.
- **Trivy SCA:** Checks application dependencies for known vulnerabilities.
- **Checkov:** Identifies infrastructure configuration issues.
- **OWASP ZAP:** Tests the running application for common web vulnerabilities.
- **Gitleaks:** Searches for exposed secrets.
- **Trivy Container:** Scans the container image for known vulnerabilities.

Using multiple tools provides broader security coverage than relying on a single scanner.

### 2. Security findings consolidation

Each scanner produces findings in its own output format.

The project uses Python scripts to consolidate these results into a common format.

The reporting process also removes duplicate findings so that the same issue is not unnecessarily reported multiple times.

This makes it easier to understand the overall security posture of the application.

### 3. Security dashboard and reporting

The pipeline generates a consolidated security report and an HTML dashboard.

The dashboard provides an overview of findings grouped by severity:

- Critical
- High
- Medium
- Low
- Informational
- Unknown

This makes it easier to understand the types of issues identified and prioritise remediation.

The generated reports are available as GitHub Actions artifacts.

### 4. Security quality gate

Finding vulnerabilities is only one part of the process. The pipeline also needs to determine whether the findings should prevent a change from progressing.

The quality gate evaluates the consolidated security findings.

The current implementation blocks the pipeline when:

- Critical severity findings are identified.
- High severity findings are identified.
- Required security scanning or reporting stages have not completed successfully.

This demonstrates how security requirements can be integrated into CI/CD pipelines instead of relying entirely on manual security reviews.

### 5. Baseline-aware vulnerability comparison

One challenge with security scanning is that existing projects may already contain hundreds of findings.

Reporting every existing issue on every pull request can create unnecessary noise.

To address this, the project compares the current scan results against a baseline generated from the latest completed security scan on `main`.

Findings are categorised as:

| Category | Meaning |
|---|---|
| New | Findings that were not present in the baseline. |
| Existing | Findings that were already present in the baseline. |
| Resolved | Findings that existed in the baseline but are no longer detected. |

The comparison uses scanner-specific fingerprints to identify findings across scans.

For example, a vulnerability in a container package should not automatically be treated as a completely new issue simply because the installed package version has changed.

This approach helps developers focus on newly introduced security issues while still retaining visibility of existing vulnerabilities.

### 6. AI-assisted security review

The project integrates n8n and Google Gemini to provide additional context about newly identified security findings.

Only new findings identified through baseline comparison are sent for AI-assisted analysis.

The AI review aims to explain:

- What the scanner detected.
- Why the finding may be a security concern.
- What the potential impact could be.
- How the issue could be investigated.
- What remediation steps may be appropriate.
- How developers can verify a potential fix.

The AI instructions also include safeguards to treat scanner findings as untrusted input and avoid inventing technical details that are not supported by the available evidence.

**Important:** AI-generated recommendations are advisory. They do not determine the pipeline's quality gate result or replace manual security validation.

### 7. Automated pull request security feedback

After the security review, n8n integrates with the GitHub API to create or update a comment on the relevant pull request.

The comment includes:

- Security scan summary.
- Findings grouped by severity.
- Quality gate result.
- Scanner execution status.
- AI-assisted review of new findings.
- Informational observations excluded from AI analysis.
- Link to the GitHub Actions workflow run.

The workflow also avoids running the AI review when no new findings are identified against the baseline.

This helps reduce unnecessary AI processing and keeps pull request feedback focused on relevant changes.

---

## AI-assisted Pull Request Security Feedback Workflow

The project also integrates n8n and Google Gemini to automate security reviews and deliver feedback directly to GitHub pull requests.

The workflow receives security findings from GitHub Actions, processes and filters them, and checks whether new findings have been introduced compared with the security baseline.

When new findings are identified, Google Gemini provides an AI-assisted security review. The workflow then creates or updates a comment on the relevant GitHub pull request.

If no new findings are identified, the AI review is skipped to avoid unnecessary processing.

The following diagram illustrates how the n8n workflow connects these components.

![AI-assisted AppSec Pull Request Feedback Workflow](Miniature%20AppSec%20-%20GitHub%20PR%20Security%20Feedback.png)

### How the n8n workflow works

1. **Receive findings:** n8n receives security findings from the GitHub Actions workflow.
2. **Process findings:** Findings are normalised, deduplicated and prepared for review.
3. **Check for new findings:** The workflow determines whether AI analysis is required.
4. **AI security review:** Google Gemini analyses new findings and provides explanations and remediation guidance.
5. **Generate PR feedback:** The workflow prepares a security report for the pull request.
6. **Check existing comments:** GitHub is checked to determine whether a security comment already exists.
7. **Create or update comment:** The workflow creates a new comment or updates the existing one.

This integration demonstrates how security automation and AI-assisted analysis can improve developer feedback without making AI responsible for security quality gate decisions.

---

## Understanding the difference between security scanning and security automation

This project demonstrates more than running security scanners.

| Capability | What it demonstrates |
|---|---|
| Security scanning | Identifying vulnerabilities and misconfigurations. |
| Findings consolidation | Bringing results from different tools into one format. |
| Deduplication | Reducing repeated findings. |
| Security reporting | Presenting findings in a consolidated dashboard. |
| Quality gates | Enforcing security requirements in CI/CD. |
| Baseline comparison | Identifying new, existing, and resolved vulnerabilities. |
| Workflow automation | Connecting security tools and development workflows. |
| AI-assisted review | Providing additional context and remediation guidance. |
| PR feedback | Making security results available to developers where they work. |

## Project structure

The repository is organised into application code, infrastructure configuration, security reporting, and CI/CD workflows.

```text
miniature-enterprise-appsec/
│
├── application/
│   └── backend/
│       └── Django application
│
├── infrastructure/
│   └── terraform/
│
├── security-reporting/
│   ├── generate_report.py
│   ├── generate_dashboard.py
│   ├── quality_gate.py
│   ├── compare_findings.py
│   └── parsed-findings.json
│
├── .github/
│   └── workflows/
│       └── application-security.yml
│
├── Miniature Enterprise AppSec Pipeline.png
├── Miniature AppSec - GitHub PR Security Feedback.png
└── README.md
```

## Getting started

### Prerequisites

To explore or run this project locally, you will need:

- Git
- Python 3.12
- Docker
- GitHub account
- Access to the security tools used by the pipeline
- n8n and Google Gemini credentials if you want to experiment with AI-assisted PR feedback

### Clone the repository

```bash
git clone https://github.com/Uppili-Security/miniature-enterprise-appsec.git
cd miniature-enterprise-appsec
```

### Explore the application

Start by exploring the Django application under:

```text
application/backend/
```

The application includes intentionally vulnerable examples that can be used to understand how security scanners identify potential issues.

### Explore the security pipeline

Review the GitHub Actions workflow:

```text
.github/workflows/application-security.yml
```

This is a good starting point for understanding how the different security tools are integrated into the CI/CD process.

### Explore the reporting scripts

Review the scripts under:

```text
security-reporting/
```

These demonstrate how scanner results can be consolidated, deduplicated, compared against a baseline, and evaluated by a security quality gate.

---

## What can you learn from this project?

If you are learning Application Security, this project provides practical examples of several important concepts.

### Application security fundamentals

- Understand the difference between SAST, DAST, SCA, and IaC scanning.
- Learn how security scanners identify potential vulnerabilities.
- Understand common security findings and their severity levels.

### DevSecOps and CI/CD

- Integrate security tools into GitHub Actions.
- Automate security checks during pull requests.
- Implement security quality gates.
- Understand how security findings can influence development workflows.

### Vulnerability management

- Consolidate findings from multiple security tools.
- Deduplicate security findings.
- Compare findings against a baseline.
- Identify new, existing, and resolved vulnerabilities.
- Prioritise security issues based on severity.

### Security automation and AI

- Automate security workflows using n8n.
- Integrate AI into security review processes.
- Generate developer-friendly remediation guidance.
- Send automated security feedback to GitHub pull requests.
- Understand the limitations and risks of AI-generated security recommendations.

## Suggested learning path

If you are new to AppSec, you can explore the project in the following order:

1. Understand the Django application and its APIs.
2. Explore the different security scanners and the findings they generate.
3. Learn how the Python scripts consolidate security findings.
4. Understand how the security quality gate works.
5. Explore how baseline comparison identifies newly introduced vulnerabilities.
6. Review the n8n workflow and understand how AI-assisted security reviews work.
7. Examine how security feedback is delivered to GitHub pull requests.

You do not need to understand every tool at once. Start with one scanner, understand its output, and gradually explore how it fits into the overall pipeline.

## Who is this project for?

This project may be useful for:

- People starting their journey in Application Security.
- Developers interested in learning secure coding practices.
- Security engineers exploring DevSecOps.
- AppSec engineers experimenting with open-source security tools.
- Anyone interested in automating vulnerability management.
- People exploring AI-assisted security workflows.

## Security notice

This project is intended for educational and demonstration purposes.

The application contains intentionally vulnerable code to demonstrate how security scanners identify potential issues.

**Do not deploy this application to a production environment or expose it to the public internet without appropriate security controls.**

Use it in a controlled environment for learning and experimentation.

## Feedback and contributions

Suggestions, improvements, and contributions are welcome.

If you find an issue, have an idea for improving the security pipeline, or want to experiment with additional AppSec automation, feel free to open an issue or submit a pull request.

The goal is to make this project a practical learning resource for anyone interested in Application Security and DevSecOps.

---
