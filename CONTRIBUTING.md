# Contributing

Thanks for contributing to Polivalent Media Downloader.

## Project boundaries

Keep the service limited to authorized public media. Do not remove or weaken the platform allowlist, authentication, one-time download behavior, temporary-storage cleanup, SSRF safeguards, or other security controls without documenting and testing the change.

## Before opening a pull request

1. Never commit passwords, cookies, tokens, downloaded media, or `.env` files.
2. Keep changes small and update the README when setup, deployment, or behavior changes.
3. Run the checks documented in the README:

   ```bash
   python3 -m compileall -q backend
   pytest -q
   cd frontend && npm ci && npm run check && npm run build
   ```

4. Explain the change, tests run, and any security implications in the pull request.
