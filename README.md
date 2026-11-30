# GitOps Demo Application

Application repository for the commit-to-production GitOps pipeline.

## Workflow

```mermaid
flowchart TD
    subgraph CI ["CI & Automated Staging"]
        A["Push / Pull Request"] --> B["Unit Tests + Docker Build"]
        C["Push to main"] --> D["GHCR Image Publish"]
        D --> E["Staging Image-Tag Commit<br/>(gitops-config)"]
        E --> F["ArgoCD Automated Staging Sync"]
    end

    subgraph CD ["Manual Production Promotion"]
        G["Manual 'Promote Production' Workflow"] --> H["Production Image-Tag Commit<br/>(gitops-config)"]
        H --> I["Explicit ArgoCD Production Sync"]
    end

    F -.->|"Verified in Staging"| G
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
