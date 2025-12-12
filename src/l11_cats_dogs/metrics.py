"""Prometheus metrics for ML model monitoring."""

from prometheus_client import Counter, Gauge, Histogram, start_http_server

# Flag to track if metrics server is already started
_metrics_server_started = False

# Total predictions counter
PREDICTION_TOTAL = Counter(
    "model_prediction_total",
    "Total number of predictions made",
    ["model_name", "predicted_class"],
)

# Prediction latency histogram (in seconds)
PREDICTION_LATENCY = Histogram(
    "model_prediction_latency_seconds",
    "Time spent making predictions",
    ["model_name"],
    buckets=(0.01, 0.025, 0.05, 0.075, 0.1, 0.25, 0.5, 0.75, 1.0, 2.5, 5.0),
)

# Prediction confidence histogram
PREDICTION_CONFIDENCE = Histogram(
    "model_prediction_confidence",
    "Confidence score of predictions",
    ["model_name", "predicted_class"],
    buckets=(0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95, 0.99, 1.0),
)

# Model loading time gauge
MODEL_LOAD_TIME = Gauge(
    "model_load_time_seconds",
    "Time taken to load the model",
    ["model_name"],
)

# Active predictions gauge
ACTIVE_PREDICTIONS = Gauge(
    "model_active_predictions",
    "Number of predictions currently being processed",
    ["model_name"],
)

# Input image size histogram
INPUT_IMAGE_SIZE = Histogram(
    "model_input_image_pixels",
    "Size of input images in total pixels",
    ["model_name"],
    buckets=(10000, 50000, 100000, 250000, 500000, 1000000, 2000000, 5000000),
)


def start_metrics_server(port: int = 8001) -> None:
    """Start the Prometheus metrics HTTP server in a background thread."""
    global _metrics_server_started
    if not _metrics_server_started:
        start_http_server(port)
        _metrics_server_started = True


def record_prediction(
    model_name: str,
    predicted_class: str,
    confidence: float,
    latency_seconds: float,
) -> None:
    """Record metrics for a single prediction."""
    PREDICTION_TOTAL.labels(
        model_name=model_name, predicted_class=predicted_class
    ).inc()
    PREDICTION_LATENCY.labels(model_name=model_name).observe(latency_seconds)
    PREDICTION_CONFIDENCE.labels(
        model_name=model_name, predicted_class=predicted_class
    ).observe(confidence)


def record_model_load_time(model_name: str, load_time_seconds: float) -> None:
    """Record the time taken to load a model."""
    MODEL_LOAD_TIME.labels(model_name=model_name).set(load_time_seconds)


def record_input_image_size(model_name: str, width: int, height: int) -> None:
    """Record the size of an input image."""
    INPUT_IMAGE_SIZE.labels(model_name=model_name).observe(width * height)
