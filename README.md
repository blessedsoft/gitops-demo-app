# GitOps Demo Application

Application repository for the commit-to-production GitOps pipeline.

## Workflow

```text
push / pull request
  -> unit tests + Docker build
push to main
  -> GHCR image publish
  -> staging image-tag commit in gitops-config
  -> ArgoCD automated staging sync
manual Promote production workflow
  -> production image-tag commit
  -> explicit ArgoCD production sync
```

## Repository setup

1. Set `GITOPS_REPOSITORY` to `OWNER/gitops-config`.
2. Add `GITOPS_TOKEN` with Contents read/write access to that repository.
3. Ensure the generated GHCR package is readable by the Kubernetes cluster.
4. Push to any branch to run tests and a Docker build. Push to `main` to publish and update staging.
5. After staging is healthy, run **Promote production image** with the tested `sha-<commit>` tag.
6. Explicitly sync the production ArgoCD Application.

## Local validation

```sh
python -m unittest discover -s app -p 'test_*.py' -v
docker build -t gitops-demo:local app
```
