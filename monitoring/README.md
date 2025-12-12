# Model Monitoring with Prometheus & Grafana

This directory contains the configuration for monitoring the ML model using Prometheus and Grafana.

## Architecture

```
┌─────────────────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│        Streamlit App        │     │   Prometheus    │     │    Grafana      │
│          (8080)             │     │    (9090)       │────▶│    (3000)       │
│                             │     │                 │     │                 │
│  ┌───────────────────────┐  │     │                 │     │  ┌───────────┐  │
│  │   Model Inference     │  │     │                 │     │  │ Dashboard │  │
│  └───────────┬───────────┘  │     │                 │     │  └───────────┘  │
│              │              │     │                 │     │                 │
│  ┌───────────▼───────────┐  │     │                 │     │                 │
│  │  Prometheus Metrics   │  │────▶│   Scrapes       │     │                 │
│  │   Server (8001)       │  │     │   /metrics      │     │                 │
│  │  (background thread)  │  │     │                 │     │                 │
│  └───────────────────────┘  │     │                 │     │                 │
└─────────────────────────────┘     └─────────────────┘     └─────────────────┘
```

The Prometheus metrics server runs as a background thread within the Streamlit process,
eliminating the need for a separate service.

## Quick Start

Start the entire monitoring stack:

```bash
docker-compose up -d
```

Access the services:
- **Streamlit App**: http://localhost:8080
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (login: admin/admin)

## Metrics Collected

### Prediction Metrics

| Metric | Type | Description |
|--------|------|-------------|
| `model_prediction_latency_seconds` | Histogram | Time spent making predictions |
| `model_prediction_confidence` | Histogram | Confidence score of predictions |
| `model_load_time_seconds` | Gauge | Time taken to load the model |
| `model_active_predictions` | Gauge | Number of predictions currently being processed |
| `model_input_image_pixels` | Histogram | Size of input images in total pixels |

### Labels

- `model_name`: Name of the model (e.g., "cats_dogs_classifier")
- `predicted_class`: The predicted class (e.g., "cat", "dog")

## Grafana Dashboard

The pre-configured dashboard includes:

1. **Summary Stats** (top row)
   - P50 Latency
   - P95 Latency
   - Median Confidence

2. **Prediction Latency** - P50, P95, P99 latency percentiles

3. **Confidence Distribution** - Confidence scores by predicted class

4. **Model Load Time** - Time taken to load the model

5. **Active Predictions** - Currently processing predictions

## Prometheus Queries

Example queries for monitoring:

```promql
# P95 latency
histogram_quantile(0.95, sum(rate(model_prediction_latency_seconds_bucket[5m])) by (le))

# Average confidence per class
histogram_quantile(0.5, sum(rate(model_prediction_confidence_bucket[5m])) by (le, predicted_class))
```

## Alerting (Optional)

To add alerts, create a `prometheus/alert_rules.yml`:

```yaml
groups:
  - name: ml-model-alerts
    rules:
      - alert: HighLatency
        expr: histogram_quantile(0.95, sum(rate(model_prediction_latency_seconds_bucket[5m])) by (le)) > 1
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High prediction latency detected"
          description: "P95 latency is above 1 second"

      - alert: LowConfidence
        expr: histogram_quantile(0.5, sum(rate(model_prediction_confidence_bucket[5m])) by (le)) < 0.7
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "Model confidence is low"
          description: "Median prediction confidence is below 70%"
```

## Production Deployment

For production (AWS ECS), you can:

1. **Use Amazon Managed Prometheus (AMP)**
   - Create an AMP workspace
   - Configure remote write in Prometheus

2. **Use Amazon Managed Grafana (AMG)**
   - Create an AMG workspace
   - Import the dashboard JSON

3. **Self-hosted on ECS**
   - Deploy Prometheus and Grafana as additional ECS services
   - Use ECS Service Discovery for scraping targets

The metrics endpoint is exposed on port 8001 of the application container.

## Troubleshooting

### Metrics not appearing in Prometheus

1. Check if the metrics endpoint is accessible:
   ```bash
   curl http://localhost:8001/metrics
   ```

2. Verify Prometheus can reach the target:
   - Go to Prometheus UI → Status → Targets
   - Check if "ml-model" target is UP

### Grafana dashboard shows "No Data"

1. Verify Prometheus datasource is configured correctly
2. Make some predictions in the Streamlit app
3. Wait for metrics to be scraped (default: 5 seconds)
4. Refresh the dashboard
