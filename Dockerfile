FROM python:3.12-slim

WORKDIR /app
COPY aggregator.py ./
COPY ad_aggregator/ ad_aggregator/

ENTRYPOINT ["python", "aggregator.py"]
