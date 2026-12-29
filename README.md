# notes-api-cicd

[![Pipeline](https://github.com/ahmadnurfaozi/notes-api-cicd/actions/workflows/pipeline.yml/badge.svg)](https://github.com/ahmadnurfaozi/notes-api-cicd/actions/workflows/pipeline.yml)

CI/CD pipeline for a small notes API (Python, PostgreSQL). Every change is tested against a real database, built into an image and scanned before it can be merged. A version tag publishes the exact image that passed.

## Pipeline

```mermaid
flowchart LR
  change[Pull request, main or tag] --> test[Lint and test with PostgreSQL]
  test --> image[Build image, smoke test, Trivy scan]
  image -->|version tag only| release[Push to GHCR, GitHub release]
```

| Job | What it checks |
| --- | --- |
| `test` | Ruff, then pytest against PostgreSQL 16 |
| `image` | The image starts with Compose, stores and returns a note, and has no fixable HIGH or CRITICAL vulnerability |
| `release` | Runs only for tags. Pushes the tested image, without building it again |

## Run it

```bash
docker compose up --detach --build --wait
curl --json '{"text": "hello"}' http://localhost:8080/notes
curl http://localhost:8080/notes
```

## Design decisions

- **Build once.** The image is built in one job and handed to the next as an artifact, so what is released is exactly what was tested.
- **Least privilege.** Jobs can only read the code. Only `release` may write packages, with a token that GitHub creates for that run.
- **Pinned actions.** Actions are pinned to a commit, because a tag can be moved to different code.
- **Small attack surface.** The container runs as a normal user, with a read-only file system and no Linux capabilities.
- **Two health endpoints.** `/health` says the process is alive, `/ready` also checks the database.

## Release a version

```bash
git tag v1.0.0
git push origin v1.0.0
```

To roll back, run the previous version. Every version keeps its own image tag.