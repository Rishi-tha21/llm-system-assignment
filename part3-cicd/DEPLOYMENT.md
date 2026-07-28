# Deployment Guidance

## Environment Strategy

- Staging: used for pre-production validation and smoke tests
- Production: uses stricter approval gates and rollback readiness

## Secrets Management

Store deployment credentials in GitHub Secrets such as:

- DEPLOY_TOKEN
- REGISTRY_USERNAME
- REGISTRY_PASSWORD

## Health Checks

- `/healthz` endpoint should return HTTP 200
- container startup should be validated before traffic is routed

## Rollback Strategy

1. Keep the previous image tag available
2. Redeploy the previous stable image if health checks fail
3. Review logs and metrics before retrying

## Monitoring Strategy

- collect application logs
- alert on latency spikes and error rate increases
- review deployment metrics after each release
