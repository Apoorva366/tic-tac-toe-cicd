# Tic-Tac-Toe CI/CD Pipeline (Flask + Docker + CircleCI)

A simple, two-player Tic-Tac-Toe web application built with **Python (Flask)** and automated using **CircleCI**, **GitHub Pull Requests**, and **Docker Hub**.

## Project Structure

```text
tic-tac-toe-cicd/
├── .circleci/
│   └── config.yml        # CircleCI pipeline (build-and-test + build-and-push)
├── templates/
│   └── index.html        # 3x3 Tic-Tac-Toe browser UI + score counter
├── tests/
│   └── test_game.py      # 13 automated pytest unit & endpoint tests
├── app.py                # Flask web server, API routes, and /health endpoint
├── game.py               # Pure game logic (winner, draw, valid move, turn switch)
├── Dockerfile            # Containerizes the app on port 8080
├── requirements.txt      # Python dependencies (Flask, pytest)
├── .dockerignore
├── .gitignore
└── README.md
```

## Features

- 3x3 interactive Tic-Tac-Toe board for players **X** and **O**
- Live turn indicator and outcome banner (`X wins`, `O wins`, or `Draw`)
- **Restart** button to play a new round while keeping the **score counter**
- `/health` endpoint returning `{"status": "ok"}` for container smoke testing
- 13 automated `pytest` tests outputting JUnit XML for CircleCI's **Tests** tab

## Local Setup (Windows / VS Code)

1. Open the `tic-tac-toe-cicd` folder in VS Code.
2. Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Run the automated unit tests:
   ```powershell
   pytest -v --junitxml=test-results/junit.xml
   ```
5. Start the web app locally:
   ```powershell
   python app.py
   ```
   Open `http://localhost:8080` in your browser (and `http://localhost:8080/health` for the health check).

## How the CircleCI Pipeline Works

The pipeline in `.circleci/config.yml` defines one workflow (`ci-cd-pipeline`) with two jobs:

1. **`build-and-test`** (runs on **every branch and pull request**):
   - Checks out the repository.
   - Restores/saves the Python virtual environment cache keyed by `requirements.txt`.
   - Runs all `pytest` unit and endpoint tests and saves results as JUnit XML.
   - Uploads test results via `store_test_results` so CircleCI displays them in the **Tests** tab.

2. **`build-and-push`** (runs **only on `main`** after `build-and-test` succeeds):
   - Checks that `DOCKERHUB_USERNAME` and `DOCKERHUB_PASSWORD` environment variables exist.
   - Starts a remote Docker engine (`setup_remote_docker`).
   - Builds the Docker image tagged with `:latest` and `:$CIRCLE_SHA1`.
   - Runs a smoke test container and verifies `/health` responds with `"ok"`.
   - Logs into Docker Hub and pushes `<DOCKERHUB_USERNAME>/tic-tac-toe-app:latest` and `:<CIRCLE_SHA1>`.

## CircleCI Environment Variables Required

In CircleCI **Project Settings -> Environment Variables**, add:

- `DOCKERHUB_USERNAME` — your Docker Hub username
- `DOCKERHUB_PASSWORD` — your Docker Hub Read & Write access token

## Screenshots Checklist for Your Report

1. **GitHub Repository**: Initial push of the project to `tic-tac-toe-cicd`.
2. **CircleCI Project Setup**: Project connected to GitHub using `.circleci/config.yml`.
3. **Environment Variables**: `DOCKERHUB_USERNAME` and `DOCKERHUB_PASSWORD` configured in CircleCI Project Settings (values are masked).
4. **Green Pipeline on `main`**: Workflow `ci-cd-pipeline` showing both `build-and-test` and `build-and-push` passed.
5. **CircleCI Tests Tab**: `build-and-test` -> **Tests** tab showing all 13 tests passing.
6. **Pull Request Workflow**: Feature branch PR on GitHub with CircleCI check passing before merge (`build-and-push` skipped on feature branch).
7. **Failing Build & Fix**: PR with an intentionally broken test failing in CircleCI, followed by the fix commit turning the check green.
8. **Branch Protection**: GitHub `main` branch protection rule requiring PRs and the CircleCI status check.
9. **Build & Push Steps + Docker Hub**: CircleCI `build-and-push` **Steps** tab showing smoke test + push, and the image tags on Docker Hub.
10. **Running Locally via Docker**: Terminal running `docker pull` / `docker run -p 8080:8080 ...` and the Tic-Tac-Toe game open in the browser at `http://localhost:8080`.

## Development Update
This project uses GitHub for version control and pull request management.
