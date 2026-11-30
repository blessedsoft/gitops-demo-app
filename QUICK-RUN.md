# GitOps Demo — Quick Run

This guide connects these repositories:

- Application: https://github.com/blessedsoft/gitops-demo-app
- GitOps configuration: https://github.com/blessedsoft/gitops-config

The flow is:

```text
push application to main
  → GitHub Actions builds and publishes ghcr.io/blessedsoft/gitops-demo
  → staging image tag is committed to gitops-config
  → Argo CD syncs staging
  → manually promote the tested tag to production
```


## 1. Configure `gitops-config`



In the `blessedsoft/gitops-config` repository, replace the placeholders as follows:





| File | Replace | With |
| --- | --- | --- |
| `base/deployment.yaml` | `ghcr.io/REPLACE_OWNER/gitops-demo` | `ghcr.io/blessedsoft/gitops-demo` |
| `overlays/staging/kustomization.yaml` | `REPLACE_OWNER` | `blessedsoft` |
| `overlays/production/kustomization.yaml` | `REPLACE_OWNER` | `blessedsoft` |
| `argocd/staging.yaml` | `REPLACE_ORG` | `blessedsoft` |
| `argocd/production.yaml` | `REPLACE_ORG` | `blessedsoft` |

The resulting Argo CD repository URL must be:

```yaml
repoURL: https://github.com/blessedsoft/gitops-config.git
```

Commit and push these changes to the `main` branch of `gitops-config`.

## 2. Create the GitHub token

In `blessedsoft/gitops-demo-app`, open:

`Settings → Secrets and variables → Actions → New repository secret`

Create a repository secret:

```text
Name: GITOPS_TOKEN
```

Use a fine-grained GitHub personal access token with:

- Repository access limited to `blessedsoft/gitops-config`
- `Contents: Read and write`

Do not use random text. The workflows use this token to clone, update, commit, and push image tags to `gitops-config`.

## 3. Make the GHCR image readable

The application workflow publishes:

```text
ghcr.io/blessedsoft/gitops-demo
```

Make the GHCR package public, or configure Kubernetes image-pull credentials if it remains private. A private package requires an image-pull secret in both target namespaces.

## 4. Run locally with Docker

From the `gitops-demo-app` directory:

```cmd
docker build -t gitops-demo:local app
docker run --rm -p 8080:8080 gitops-demo:local
```

Verify the service:

```cmd
curl.exe http://localhost:8080/healthz
```

Expected response:

```json
{"status": "ok", "version": "dev"}
```

Run unit tests when Python 3.12 is installed:

```cmd
python -m unittest discover -s app -p "test_*.py" -v
```

## 5. Install the Argo CD applications

Install Argo CD in the Kubernetes cluster:

```cmd
kubectl create namespace argocd
kubectl apply -n argocd --server-side --force-conflicts -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl -n argocd wait --for=condition=Available deployment/argocd-server --timeout=180s
```

Then, from a local clone of `gitops-config`, run:

```cmd
kubectl apply -f namespaces.yaml
kubectl apply -f argocd/staging.yaml
kubectl apply -f argocd/production.yaml
```

Staging is configured for automatic sync. Production is intentionally manual.

Check Argo CD or use:

```cmd
kubectl -n gitops-staging get pods
kubectl -n gitops-production get pods
kubectl -n gitops-staging rollout status deployment/gitops-demo
```

## 6. Publish and deploy  staging

Commit an application change and push it to `main`:

```cmd
git add .
git commit -m "Update demo application"
git push origin main
```

The `Build, test and publish` workflow will:

1. Run the unit tests.
2. Build the Docker image.
3. Publish a SHA-tagged image to GHCR.
4. Update `overlays/staging/kustomization.yaml` in `gitops-config`.
5. Let Argo CD automatically sync staging.

Watch the workflow at:

https://github.com/blessedsoft/gitops-demo-app/actions

The generated staging tag has this format:

```text
sha-<application-commit-sha>
```

## 7. Promote to production

After staging is healthy, open the **Promote production image** workflow and select **Run workflow**.

Enter the exact tested staging tag, for example:

```text
sha-0123456789abcdef0123456789abcdef01234567
```

The workflow updates `overlays/production/kustomization.yaml` in `gitops-config`.

Because production is manual, explicitly sync the production Argo CD application after that commit:

```cmd
argocd app sync gitops-demo-production
kubectl -n gitops-production rollout status deployment/gitops-demo
```

## Common failures

| Symptom | Check |
|---|---|
| `GITOPS_TOKEN` check fails | The secret is missing, misspelled, expired, or lacks Contents write permission. |
| GitOps commit fails with permission denied | The token must have access to `blessedsoft/gitops-config`. |
| Argo CD cannot pull the image | Make the GHCR package public or configure an image-pull secret. |
| Argo CD repository not found | Confirm both `argocd/*.yaml` files use `https://github.com/blessedsoft/gitops-config.git`. |
| Image pull or deployment uses the wrong owner | Confirm every deployable `REPLACE_OWNER` value is `blessedsoft`. |
| Production does not change automatically | This is expected; run an explicit production sync. |
