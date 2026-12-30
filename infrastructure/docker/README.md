# Langtang Processing Containers

This directory contains Dockerfiles and execution instructions
for containerized environmental data processing workflows.

## Temperature Statistics Processor

The temperature processor validates station observations and
calculates descriptive temperature statistics.

### Requirements

- Docker Engine or Docker Desktop
- Linux container support
- Windows PowerShell for the examples below

### Build

Run from the repository root.

```powershell
docker build -f infrastructure/docker/temperature-processor.Dockerfile -t langtang-temperature-processor:0.1.0 .
```

### Input format

The processor requires at least two valid observations.

```csv
station,temperature_c
Langtang,5
Kyanjin,3
Yala,1
```

These observations are synthetic test data.

### Execution

Save the sample CSV as `data/raw/docker_test_observations.csv`.

```powershell
$raw = (Resolve-Path .\data\raw).Path
$processed = (Resolve-Path .\data\processed).Path

docker run --rm `
    --network none `
    --read-only `
    --cap-drop ALL `
    --security-opt no-new-privileges=true `
    --mount "type=bind,source=$raw,target=/data/raw,readonly" `
    --mount "type=bind,source=$processed,target=/data/processed" `
    langtang-temperature-processor:0.1.0 `
    --input /data/raw/docker_test_observations.csv `
    --output /data/processed/docker_temperature_statistics.csv
```

### Output

| Metric             | Description               |
| ------------------ | ------------------------- |
| observation_count  | Number of observations    |
| mean_temperature_c | Arithmetic mean           |
| min_temperature_c  | Minimum temperature       |
| max_temperature_c  | Maximum temperature       |
| std_temperature_c  | Sample standard deviation |

### Exit codes

| Code | Meaning                        |
| ---- | ------------------------------ |
| 0    | Successful execution           |
| 1    | Processing or validation error |
| 2    | Invalid command-line arguments |

### Data protection

- Mount raw observations as read-only.
- Store generated results outside the container.
- Run the processor as a non-root user.
- Disable external networking for local processing.
- Use `--overwrite` only when replacing existing results intentionally.
- Compare source checksums before and after processing.

### Reproducibility

Record the Git commit, source dataset checksum, base image
digest, container image ID and generated output checksum for
research experiments.

The Python base image tag can change over time. Pin a verified
image digest when preparing a reproducible research release.
