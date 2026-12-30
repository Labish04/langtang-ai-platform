# Langtang AI Platform

An explainable, uncertainty-aware multi-hazard monitoring and
prediction research platform for the Langtang Catchment, Nepal.

## Project Overview

The Langtang AI Platform is a research project designed to integrate
environmental observations, geospatial datasets and machine learning
techniques for understanding multi-hazard interactions in high-mountain
environments.

The platform is designed around four interconnected environmental
domains.

| Domain      | Research Focus                                            |
| ----------- | --------------------------------------------------------- |
| Atmosphere  | Precipitation, temperature and meteorological conditions  |
| Cryosphere  | Snow cover, glaciers and snowmelt processes               |
| Hydrosphere | River discharge, runoff and hydrological processes        |
| Geosphere   | Terrain characteristics, slope instability and landslides |

## Research Objective

Develop an explainable, uncertainty-aware framework for monitoring
and predicting interacting environmental hazards in the Langtang
Catchment.

The research aims to:

- Integrate heterogeneous environmental and geospatial datasets.
- Develop domain-specific machine learning models.
- Investigate interactions and cascading relationships among hazards.
- Quantify predictive uncertainty.
- Provide interpretable model predictions.
- Establish reproducible data processing and experimentation workflows.

## Development Status

The project is currently in the development environment and
infrastructure preparation stage.

Environmental models, hazard predictions and operational monitoring
capabilities are planned for subsequent research phases.

## Prerequisites

The current development environment requires the following tools.

| Tool   | Version                     | Purpose                                     |
| ------ | --------------------------- | ------------------------------------------- |
| Python | 3.12 or higher              | Application development and data processing |
| Git    | 2.x                         | Version control                             |
| pip    | Compatible with Python 3.12 | Python package management                   |

### Recommended Development Tools

- Visual Studio Code
- Microsoft Python extension
- Pylance extension
- Windows PowerShell

### Python Dependencies

Project dependencies are managed through `pyproject.toml`.

| Package       | Version | Purpose                   |
| ------------- | ------- | ------------------------- |
| NumPy         | 2.6.0   | Numerical computation     |
| python-dotenv | 1.2.5   | Environment configuration |

Setuptools is used as the Python build backend.

## Repository Structure

```text
langtang-ai-platform/
├── .github/
├── .vscode/
├── backend/
├── configs/
├── data/
├── data-platform/
├── docs/
├── frontend/
├── infrastructure/
├── ml-platform/
├── notebooks/
├── shared/
├── tests/
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

### Directory Responsibilities

| Directory         | Responsibility                                                |
| ----------------- | ------------------------------------------------------------- |
| `.github/`        | GitHub Actions and automation workflows                       |
| `.vscode/`        | Shared development environment settings                       |
| `backend/`        | FastAPI application, APIs and business logic                  |
| `configs/`        | Environment loading and configuration validation              |
| `data/`           | Local datasets and generated data products                    |
| `data-platform/`  | Data ingestion, validation and processing pipelines           |
| `docs/`           | Research documentation and technical specifications           |
| `frontend/`       | Monitoring dashboard and geospatial visualization             |
| `infrastructure/` | Containerization, deployment and infrastructure configuration |
| `ml-platform/`    | Machine learning, evaluation and explainability               |
| `notebooks/`      | Exploratory analysis and research experiments                 |
| `shared/`         | Common utilities, schemas and database migrations             |
| `tests/`          | Automated unit and integration tests                          |

Several directories are reserved for functionality planned in future
development phases.

## Development Environment Setup

The following instructions use Windows PowerShell and Python 3.12.

### 1. Clone the Repository

```powershell
git clone https://github.com/Labish04/langtang-ai-platform.git
Set-Location .\langtang-ai-platform
```

### 2. Verify Python Installation

```powershell
py -3.12 --version
```

The project has been tested using Python 3.12.10.

### 3. Create a Virtual Environment

```powershell
py -3.12 -m venv .venv
```

The virtual environment isolates project dependencies from the
system Python installation.

### 4. Activate the Virtual Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

Verify the active Python interpreter.

```powershell
python -c "import sys; print(sys.executable)"
```

The interpreter path should point to `.venv\Scripts\python.exe`
inside the project directory.

### 5. Install Project Dependencies

Install the project in editable mode for local development.

```powershell
python -m pip install -e .
```

Editable installation allows changes to existing Python source
files to take effect without reinstalling the project.

Reinstall the project after modifying dependency declarations
or package discovery settings in `pyproject.toml`.

### 6. Verify Installation

```powershell
python -m pip list
python -m pip check
python -I -c "import configs; print(configs.__file__)"
```

The `configs` package should resolve to the original source
directory within the repository.

### 7. Configure Visual Studio Code

1. Open the repository root in Visual Studio Code.
2. Open the Command Palette using `Ctrl + Shift + P`.
3. Select `Python: Select Interpreter`.
4. Choose `.venv\Scripts\python.exe`.
5. Open a new integrated terminal.

### 8. Deactivate the Virtual Environment

When development is complete, deactivate the environment.

```powershell
deactivate
```

Activate the virtual environment again before continuing development.

## Environment Configuration

Environment configuration is managed through `configs/settings.py`
using Python's `os` module and `python-dotenv`.

### Environment Files

| File                  | Purpose                              | Git Tracking |
| --------------------- | ------------------------------------ | ------------ |
| `.env.example`        | Shared configuration template        | Tracked      |
| `.env`                | Local environment configuration      | Ignored      |
| `configs/settings.py` | Configuration loading and validation | Tracked      |

### Create a Local Environment File

From the repository root, create a local configuration file if
one does not already exist.

```powershell
if (-not (Test-Path .\.env)) {
    Copy-Item .\.env.example .\.env
}
```

Update `.env` according to your local development requirements.

Never commit database passwords, API keys, access tokens or other
sensitive credentials to the repository.

### Application Settings

| Variable    | Type    | Default              | Description             |
| ----------- | ------- | -------------------- | ----------------------- |
| `APP_NAME`  | String  | Langtang AI Platform | Application name        |
| `APP_ENV`   | String  | development          | Application environment |
| `APP_DEBUG` | Boolean | false                | Debug mode              |

### Backend Settings

| Variable   | Type    | Default   | Description     |
| ---------- | ------- | --------- | --------------- |
| `API_HOST` | String  | 127.0.0.1 | API server host |
| `API_PORT` | Integer | 8000      | API server port |

### PostgreSQL Settings

| Variable            | Type           | Default       | Description       |
| ------------------- | -------------- | ------------- | ----------------- |
| `POSTGRES_HOST`     | String         | localhost     | Database host     |
| `POSTGRES_PORT`     | Integer        | 5432          | Database port     |
| `POSTGRES_DB`       | String         | langtang_db   | Database name     |
| `POSTGRES_USER`     | String         | langtang_user | Database username |
| `POSTGRES_PASSWORD` | String or None | None          | Database password |

The defaults above are defined in `configs/settings.py` and apply
when the corresponding environment variables are absent.

The `.env.example` template enables debug mode for local development
and leaves the database password empty. Configure credentials before
connecting to PostgreSQL.

### Configuration Precedence

Configuration values are resolved in the following order, from
highest to lowest priority.

1. Existing process environment variables.
2. Values loaded from the local `.env` file.
3. Default values defined in `configs/settings.py`.

```text
Process Environment Variables
              |
              v
         Local .env
              |
              v
       Python Defaults
```

The configuration loader uses `override=False` to preserve existing
environment variables.

### Configuration Validation

Boolean values are normalized by removing surrounding whitespace
and converting text to lowercase.

| Boolean Result | Accepted Values   |
| -------------- | ----------------- |
| `True`         | true, 1, yes, on  |
| `False`        | false, 0, no, off |

API and PostgreSQL ports must be integers between 1 and 65535,
inclusive.

Invalid Boolean values, invalid integers and out-of-range ports
raise a `ValueError` during configuration loading.

### Verify Environment Configuration

With the virtual environment activated, run the following command
from the repository root.

```powershell
python -c "from configs import settings; print(settings.APP_NAME); print(settings.APP_ENV); print(settings.APP_DEBUG)"
```

Verify the configured ports.

```powershell
python -c "from configs import settings; print(settings.API_PORT); print(settings.POSTGRES_PORT)"
```

Check whether a database password has been configured without
displaying its value.

```powershell
python -c "from configs import settings; print('Password configured:', bool(settings.POSTGRES_PASSWORD))"
```

Configuration values are loaded when the settings module is imported.
Restart running Python processes after changing configuration values.

## Running Tests

The project uses Python's built-in `unittest` framework for
automated testing.

### Test Structure

```text
tests/
├── test_workspace.py
├── test_settings.py
└── test_settings_integration.py
```

| Test File                      | Responsibility                                                |
| ------------------------------ | ------------------------------------------------------------- |
| `test_workspace.py`            | Python environment, repository structure and project metadata |
| `test_settings.py`             | Boolean and integer configuration validation                  |
| `test_settings_integration.py` | Environment loading, configuration precedence and validation  |

### Run All Tests

Activate the project's `.venv` environment and execute the following
command from the repository root.

```powershell
python -m unittest discover -s tests -v
```

A successful execution ends with `OK`.

### Run Workspace Tests

```powershell
python -m unittest discover -s tests -p "test_workspace.py" -v
```

### Run Configuration Unit Tests

```powershell
python -m unittest discover -s tests -p "test_settings.py" -v
```

### Run Configuration Integration Tests

```powershell
python -m unittest discover -s tests -p "test_settings_integration.py" -v
```

### Run Specific Test Classes

Run Boolean validation tests.

```powershell
python -m unittest discover -s tests -k TestBooleanSettings -v
```

Run integer validation tests.

```powershell
python -m unittest discover -s tests -k TestIntegerSettings -v
```

### Testing Conventions

- Place automated tests inside the `tests/` directory.
- Prefix test filenames and test methods with `test_`.
- Test valid inputs, invalid inputs and boundary conditions.
- Use temporary files for isolated configuration testing.
- Avoid modifying actual development credentials during testing.
- Run the complete test suite before submitting a pull request.

## Data Directory Conventions

The project organizes environmental datasets according to their
processing stage.

```text
data/
├── raw/
├── interim/
├── processed/
└── features/
```

| Directory         | Purpose                                             |
| ----------------- | --------------------------------------------------- |
| `data/raw/`       | Original observations and downloaded source files   |
| `data/interim/`   | Intermediate transformations and temporary datasets |
| `data/processed/` | Cleaned, standardized and validated observations    |
| `data/features/`  | Engineered features prepared for machine learning   |

### Data Processing Lifecycle

```text
External Data Sources
        |
        v
     Raw Data
        |
        v
  Intermediate Data
        |
        v
   Processed Data
        |
        v
 Engineered Features
        |
        v
 Machine Learning
```

### Data Management Rules

- Preserve original observations without modification.
- Perform transformations using reproducible processing scripts.
- Document data sources, units and processing assumptions.
- Preserve missing-value indicators and quality information.
- Prevent temporal data leakage during feature engineering.
- Keep large datasets and generated data products outside Git.

Dataset files are excluded from version control through `.gitignore`.
Placeholder files preserve the directory structure.

### Dataset Documentation

Dataset inventories, metadata templates and provenance requirements
are maintained in the [Dataset Documentation](docs/datasets/README.md).

## Git Workflow

The project uses a feature branch workflow with pull requests
for integrating changes into `main`.

### Branch Naming Conventions

| Prefix      | Purpose                |
| ----------- | ---------------------- |
| `feat/`     | New functionality      |
| `fix/`      | Bug fixes              |
| `docs/`     | Documentation          |
| `test/`     | Automated testing      |
| `refactor/` | Code restructuring     |
| `chore/`    | Maintenance tasks      |
| `ci/`       | Continuous integration |

### Development Workflow

Start from an updated main branch with a clean working tree.

```powershell
git switch main
git pull --ff-only origin main
git switch -c feat/example-feature
```

Implement the changes and run the test suite.

```powershell
python -m unittest discover -s tests -v
```

Review the changes before staging.

```powershell
git status
git diff
```

Stage the intended files and inspect the staged changes.
Replace the example file path with the files being committed.

```powershell
git add path/to/file
git diff --cached
git diff --cached --check
```

Commit and push the feature branch.

```powershell
git commit -m "feat: implement example feature"
git push -u origin feat/example-feature
```

Open a pull request on GitHub targeting `main`.

After the pull request is merged, synchronize the local repository.

```powershell
git switch main
git pull --ff-only origin main
git fetch --prune origin
```

Delete the local feature branch after confirming that its changes
have been merged.

```powershell
git branch -d feat/example-feature
```

### Commit Message Conventions

Use descriptive commit messages following the Conventional Commits
format.

```text
<type>: <short description>
```

Examples:

```text
feat: add environment configuration
fix: validate PostgreSQL port boundaries
docs: document dataset provenance
test: add configuration integration tests
build: configure Python package dependencies
ci: add automated Python tests
```

### Pull Request Guidelines

- Describe the purpose and scope of the changes.
- Explain important implementation decisions.
- Include relevant testing results.
- Review changes for sensitive information.
- Resolve conflicts and failing checks before merging.

## Development Roadmap

The platform will be developed incrementally, beginning with
reproducible development infrastructure and progressing towards
environmental modelling and multi-hazard assessment.

| Phase | Development Area                                            | Status      |
| ----- | ----------------------------------------------------------- | ----------- |
| 01    | Repository structure and development environment            | In progress |
| 02    | PostgreSQL, PostGIS and Docker infrastructure               | Planned     |
| 03    | Dataset inventory and acquisition                           | Planned     |
| 04    | Data ingestion and validation pipelines                     | Planned     |
| 05    | Exploratory data analysis and research replication          | Planned     |
| 06    | Geospatial processing and environmental feature engineering | Planned     |
| 07    | Domain-specific machine learning models                     | Planned     |
| 08    | Multi-hazard integration and interaction modelling          | Planned     |
| 09    | Explainability and uncertainty quantification               | Planned     |
| 10    | Model evaluation and scientific validation                  | Planned     |
| 11    | FastAPI backend and model serving                           | Planned     |
| 12    | Interactive monitoring dashboard                            | Planned     |
| 13    | Deployment, automation and monitoring                       | Planned     |

The roadmap may evolve according to dataset availability,
experimental results and scientific validation requirements.

## Research Disclaimer

This platform is an experimental research project under development.

Its outputs require independent scientific validation before use
in operational hazard forecasting, emergency response or public
safety decisions.

## Containerized Data Processing

The platform supports containerized temperature observation
validation and descriptive statistical processing.

The temperature processor provides:

- CSV structure and observation validation.
- Descriptive temperature statistics.
- Read-only access to raw observations.
- Explicit output overwrite protection.
- Independent command-line execution.
- Non-root container execution.

See the [Docker processing documentation](infrastructure/docker/README.md)
for build instructions, input requirements and execution examples.

The current example uses synthetic observations for development
and verification.
