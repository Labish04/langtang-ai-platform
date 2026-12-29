# Dataset Documentation

This directory maintains the dataset inventory, source references,
metadata and data provenance records for the Langtang AI Platform.

## Purpose

Dataset documentation supports reproducible research, data quality
assessment and traceability throughout the machine learning lifecycle.

## Environmental Domains

| Domain      | Dataset Categories                                  |
| ----------- | --------------------------------------------------- |
| Atmosphere  | Precipitation, temperature, humidity and wind       |
| Cryosphere  | Snow cover, glaciers and snow water equivalent      |
| Hydrosphere | River discharge, water levels and runoff            |
| Geosphere   | Elevation, slope, geology and landslide inventories |

## Data Management Principles

- Preserve original datasets without modification.
- Record the source and acquisition date of each dataset.
- Document measurement units and missing-value conventions.
- Maintain a record of preprocessing and feature engineering.
- Preserve data quality flags and uncertainty information.
- Respect dataset licensing and redistribution restrictions.
- Keep credentials and restricted information outside Git.
- Prevent future observations from leaking into prediction features.

## Dataset Inventory

No datasets have been registered in this inventory yet.

## Dataset Documentation Template

Create a separate Markdown file for each dataset using the
following template.

```markdown
# Dataset Name

## Identification

| Field                | Value |
| -------------------- | ----- |
| Dataset ID           |       |
| Environmental Domain |       |
| Data Provider        |       |
| Dataset Version      |       |
| Source URL           |       |
| DOI                  |       |
| Acquisition Date     |       |
| License              |       |

## Spatial and Temporal Coverage

| Field                       | Value |
| --------------------------- | ----- |
| Geographic Coverage         |       |
| Spatial Resolution          |       |
| Coordinate Reference System |       |
| Start Date                  |       |
| End Date                    |       |
| Temporal Resolution         |       |
| Time Zone                   |       |

## Variables

| Variable | Description | Unit | Missing Value Code |
| -------- | ----------- | ---- | ------------------ |
|          |             |      |                    |

## Storage and Integrity

| Field                 | Value |
| --------------------- | ----- |
| File Format           |       |
| Relative Storage Path |       |
| File Size             |       |
| SHA-256 Checksum      |       |

## Data Quality

Document missing observations, measurement uncertainty,
sensor limitations and known quality issues.

## Processing History

| Date | Processing Step | Script | Git Commit |
| ---- | --------------- | ------ | ---------- |
|      |                 |        |            |

## References

Include relevant scientific publications, dataset citations
and provider documentation.
```
