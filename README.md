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

1. Add `GITOPS_TOKEN` as a repository secret in `blessedsoft/gitops-demo-app`; it needs Contents read/write access to `blessedsoft/gitops-config`.
2. Ensure the generated `ghcr.io/blessedsoft/gitops-demo` package is readable by the Kubernetes cluster.
3. Push to any branch to run tests and a Docker build. Push to `main` to publish and update staging.
4. After staging is healthy, run **Promote production image** with the tested `sha-<commit>` tag.
5. Explicitly sync the production ArgoCD Application.

The workflows are already configured for `blessedsoft/gitops-config`.

## Local validation

```sh
python -m unittest discover -s app -p 'test_*.py' -v
docker build -t gitops-demo:local app
```


## Evidence
### Successful GitHub Actions workflow
![GitHub Actions workflow](github-actions.png)

### Argo CD applications showing Synced and Healthy
![argo-cd](argo-cd.png)

### Running Kubernetes pods and successful rollout
![Kubernetes](k8s.png)

### Application
![Application](image.png)

## Promote Production Image
![Promote Image](promote.png)
![Promote-2](promote-2.png)