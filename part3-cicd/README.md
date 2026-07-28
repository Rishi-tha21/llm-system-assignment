# Part 3 CI/CD Notes

This folder contains deployment scaffolding for the assignment.

- deployment-config.yaml: example Kubernetes deployment manifest
- The GitHub workflow uses GitHub Secrets for deployment credentials and environment-specific settings.
- In production, deployments should be gated by tests, health checks, and a rollback plan.
