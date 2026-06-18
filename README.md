# Serverless Domain Health Monitor

An automated, event-driven serverless architecture built on Google Cloud Platform (GCP) to monitor the health of domains. It checks DNS resolution, SSL certificate validity, and HTTP response status.

## Architecture
* **Compute:** Google Cloud Run Job (executes the Python health check script).
* **Scheduling:** Google Cloud Scheduler (triggers the job every 6 hours).
* **Storage:** Google Cloud Storage (archives JSON reports of the health checks).
* **Alerting:** Google Cloud Logging & Monitoring (detects failures and triggers email alerts).

## Files Included
* `main.py`: The core Python script that performs the network requests and saves the data.
* `requirements.txt`: Python dependencies (`requests`, `dnspython`, `google-cloud-storage`).
* `Dockerfile`: Container instructions for the Cloud Run Job build process.

## How it Works
1. Cloud Scheduler triggers the Cloud Run Job on a cron schedule.
2. The job iterates through a list of domains, attempting to resolve DNS, verify SSL on port 443, and receive a 200-level HTTP response.
3. The results are compiled into a JSON file and pushed to a GCS bucket.
4. If a domain fails its check, the script prints a `CRITICAL ALERT` payload to the logs.
5. A Log-Based Alerting Policy intercepts the critical payload and routes an email notification to the engineering team.
