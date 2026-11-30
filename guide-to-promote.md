# Guide to Promote Staging to Production

This guide promotes the exact image already tested in staging.

Repositories:

- Application: https://github.com/blessedsoft/gitops-demo-app
- GitOps configuration: https://github.com/blessedsoft/gitops-config

Production is intentionally manual. It will not deploy just because staging is healthy.

## 1. Confirm staging is healthy

From Command Prompt:

```cmd
kubectl -n argocd get applications
kubectl -n gitops-staging get deployment,pods,svc
kubectl -n gitops-staging rollout status deployment/gitops-demo --timeout=180s
```

Do not promote until staging shows:

```text
gitops-demo-staging   Synced   Healthy
```

The staging image tag can be read from the GitOps checkout:

```cmd
cd /d C:\Users\<your-user>\Desktop\DEVSECOPS_PROJECTS\caps-project\platform-eng\gitops-config
git pull origin main
findstr newTag overlays\staging\kustomization.yaml
```

Example:

```text
newTag: sha-efc331f1af6655a9a134aece393a8a2e383562cf
```

Copy the complete tag value. Production must use exactly this tag.

## 2. Run the production promotion workflow

Open:

https://github.com/blessedsoft/gitops-demo-app/actions

1. Select **Promote production image**.
2. Select **Run workflow**.
3. Select the `main` branch.
4. Enter the exact staging tag, for example:

   ```text
   sha-efc331f1af6655a9a134aece393a8a2e383562cf
   ```

5. Start the workflow.

The workflow updates:

```text
overlays/production/kustomization.yaml
```

Wait for the workflow to finish successfully.

## 3. Confirm the production GitOps tag

In Command Prompt:

```cmd
cd /d C:\Users\<your-user>\Desktop\DEVSECOPS_PROJECTS\caps-project\platform-eng\gitops-config
git pull origin main
findstr newTag overlays\production\kustomization.yaml
```

The production tag must match the staging tag exactly.

## 4. Trigger the one-time production sync

The production Argo CD Application has automated sync disabled by design. Trigger a one-time sync with this single-line Command Prompt command:

```cmd
kubectl -n argocd patch application gitops-demo-production --type=merge --patch "{\"operation\":{\"sync\":{}}}"
```

Paste the command as one physical line. Do not press Enter in the middle of the command.

Expected output:

```text
application.argoproj.io/gitops-demo-production patched
```

If the command reports a JSON parsing error, retry with this one-line JSON patch:

```cmd
kubectl -n argocd patch application gitops-demo-production --type=json --patch "[{\"op\":\"add\",\"path\":\"/operation\",\"value\":{\"sync\":{}}}]"
```

## 5. Verify production

Run:

```cmd
kubectl -n argocd get applications
kubectl -n gitops-production get deployment,pods,svc
kubectl -n gitops-production rollout status deployment/gitops-demo --timeout=180s
```

Expected Argo CD status:

```text
gitops-demo-production   Synced   Healthy
```

Expected production workload:

```text
deployment.apps/gitops-demo   2/2
```

Both production pods should show `1/1 Running`.

## 6. Test the production service

Port-forward the production service:

```cmd
kubectl -n gitops-production port-forward service/gitops-demo 8081:8080
```

Keep that Command Prompt window open. In a second Command Prompt window, run:

```cmd
curl.exe http://localhost:8081/healthz
```

Expected response:

```json
{"status": "ok", "version": "dev"}
```

Stop port forwarding with `Ctrl+C` when finished.

## Evidence to capture

Capture these screenshots for the promotion evidence:

1. Successful **Promote production image** GitHub Actions run.
2. `findstr newTag overlays\production\kustomization.yaml` showing the tested tag.
3. `kubectl -n argocd get applications` showing production `Synced` and `Healthy`.
4. `kubectl -n gitops-production get deployment,pods,svc` showing two running replicas.
5. Successful production rollout status.
6. `curl.exe` returning the health response.

Never include the value of `GITOPS_TOKEN` in screenshots.

## Troubleshooting

### Production remains `OutOfSync` and `Missing`

The production Application has not been synced. Run the one-time sync command in section 4.

### Production pod is `ImagePullBackOff`

Confirm the image tag matches staging exactly:

```cmd
findstr newTag overlays\staging\kustomization.yaml
findstr newTag overlays\production\kustomization.yaml
```

Then inspect the pod event:

```cmd
kubectl -n gitops-production describe pod
```

### Production is `Degraded`

Check deployment events and logs:

```cmd
kubectl -n gitops-production describe deployment gitops-demo
kubectl -n gitops-production logs deployment/gitops-demo
```

