# Linka web app

The repository is configured as two Vercel services:

- `web-app` serves the Linka interface from `public/` and proxies `/api/scan` and `/api/health` to the model service.
- `ml` privately fetches the submitted public website, extracts its 26 URL/HTML features, and runs the trained XGBoost model.

## Deploy this project on Vercel

1. Commit and push the current project files, including the root `vercel.json`, to the GitHub branch you want Vercel to deploy. Local edits are not included until they are pushed.
2. In Vercel, choose **Add New → Project**, import this repository, and use the repository root as the project root so it can read `vercel.json` and both service folders.
3. Make sure Vercel Services is available for the project. Services are currently in beta.
4. Deploy. The `/api/*` and other public paths route to `web-app`; `ml` has no public rewrite and is reached through the `ML_SERVICE_URL` binding. Vercel injects this variable automatically; do not create it yourself.
5. Use the deployment's single domain. The form checks `/api/health`, then sends a scan to `/api/scan`; if the ML service is unavailable, the page switches to its clearly marked frontend preview and does not show a fake model score.

The web service includes `public/**` in its Flask function bundle so the home route and asset routes continue to work when all paths are routed through the Flask service.

## Local development

Install a current Vercel CLI, then run from the repository root:

```powershell
npx vercel@latest dev --local
```

The CLI runs both services and injects the binding for local calls. The ML service uses the included `xgboost.pkl` and `feature_names.pkl`; its CPU-only runtime dependencies are kept in `ml/requirements.txt`.

## MVP limits

This is a prototype URL checker. The model's output is a prediction, not a security guarantee. The ML service limits redirects, fetch time, and downloaded HTML size, and rejects hosts resolving to non-public IPs. Review the URL fetching and traffic limits before presenting it as a public service. The model may also need a matching Python/XGBoost environment if Vercel reports a pickle compatibility error.
