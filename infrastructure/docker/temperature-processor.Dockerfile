FROM python:3.12-slim

LABEL org.opencontainers.image.title="Langtang Temperature Processor" \
      org.opencontainers.image.description="Temperature observation validation and descriptive statistics" \
      org.opencontainers.image.version="0.1.0"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN groupadd --gid 10001 langtang \
    && useradd \
        --uid 10001 \
        --gid 10001 \
        --no-create-home \
        --shell /usr/sbin/nologin \
        langtang

COPY data-platform/processing/temperature_statistics.py /app/temperature_statistics.py

USER 10001:10001

ENTRYPOINT ["python", "/app/temperature_statistics.py"]

CMD ["--help"]