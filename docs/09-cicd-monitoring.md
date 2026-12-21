@'
# Phase 9 — CI/CD and Monitoring

**Project:** AgroLens  
**Status:** Complete  
**CI/CD:** GitHub Actions  
**Cloud monitoring:** Amazon CloudWatch  
**AWS region:** eu-west-1

## 1. Objective

This phase improves the reliability and operational visibility of the AgroLens data pipeline through automated testing, Airflow retry and notification settings, and AWS monitoring.

## 2. Continuous Integration with GitHub Actions

The GitHub Actions workflow is defined in:

`.github/workflows/ci.yml`

The workflow runs when code is pushed or a pull request is opened against the `ci/cd_and_monitoring` branch.

### Workflow configuration

- Runner: GitHub-hosted Ubuntu.
- Python version: 3.13.
- Dependencies: Installed from `requirements.txt`.
- Automated tests: Executed using `python -m pytest tests -v`.
- Repository permissions: Read-only contents access.

The workflow completed successfully, confirming that the automated Python test suite passed in the GitHub Actions environment.

## 3. Airflow Reliability and Notifications

The `agrolens_pipeline` DAG was configured with retry and failure-notification settings.

| Setting | Configuration |
|---|---|
| Number of retries | 2 |
| Retry delay | 5 minutes |
| Failure email notification | Enabled |
| Retry email notification | Disabled |

The email notification configuration was tested successfully. This provides notification when a task ultimately fails, while allowing retry attempts to take place without sending separate retry emails.

## 4. AWS Monitoring

Amazon CloudWatch was configured to monitor the AgroLens AWS infrastructure.

### CloudWatch dashboard

Dashboard: `AgroLens-Monitoring`

The dashboard includes monitoring for:

- Redshift Serverless compute capacity.
- Redshift database connections.
- Redshift charged seconds.
- S3 bucket storage.

### CloudWatch alarms

| Alarm | Monitored condition |
|---|---|
| `AgroLens-S3-Storage` | S3 bucket storage exceeds 1 GB |
| `AgroLens-Redshift-High-Compute` | Redshift compute capacity exceeds 4 RPU |

The alarms are configured to send notifications through the SNS topic `agrolens-cloudwatch-alerts`.

The SNS email subscription was confirmed.

Redshift metrics may show insufficient data during periods when the warehouse is idle. This is expected when there is no recent metric activity to evaluate.

## 5. AWS Budget Monitoring

An AWS monthly budget of **$15** was configured to help control infrastructure spending.

Budget notifications are configured at:

- 50% of the monthly budget.
- 80% of the monthly budget.
- 100% of the monthly budget.

A Redshift Serverless monthly usage limit was also configured to provide an additional cost-control measure.

## 6. Phase Outcome

Phase 9 established automated Python testing through GitHub Actions, improved Airflow task reliability through retries and failure notifications, and added CloudWatch monitoring and budget alerts.

These controls provide a foundation for monitoring the pipeline, identifying failures, and managing cloud infrastructure costs.

## 7. Next Phase

**Phase 10 — Final Testing and Verification**

The next phase will focus on validating the complete AgroLens project, reviewing pipeline and analytics outputs, checking documentation, and preparing the project for final presentation.
'@ | Set-Content -Encoding utf8 .\docs\09-cicd-monitoring.md