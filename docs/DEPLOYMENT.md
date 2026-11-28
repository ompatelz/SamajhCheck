# Running and deploying SamajhCheck

The source runs without provider secrets in guided interpretation mode. A local HTTP smoke test has now exercised the actual server over a loopback socket. This does not establish browser speech accuracy, real optional-provider behavior or public-host reliability.

## Local start

Use Python 3.12 for the same version as CI. Node is only needed for optional browser regression tests and PDF rendering, not to serve the app.

From the repository root:

```sh
python -m venv .venv
# macOS/Linux:
. .venv/bin/activate
# Windows PowerShell instead:
# .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000` in Chrome or Edge. On Windows, `run.ps1` also starts the server from its own directory. If port 8000 is already occupied, use another port in both the command and browser URL. This prototype is one Python service serving static HTML/CSS/JavaScript; no frontend build is required.

Use `python tools/smoke.py` to start a temporary server on an available port and exercise a complete no-key HTTP session. It uses an isolated temporary database and removes only its own server on completion. It checks health, source serving, session-token access, answer confirmation/idempotency, no interim evidence, two independent questions, the final record and deletion. It has a bounded startup deadline and returns a nonzero exit code on failure. No speech or AI-provider calls are made.

## Container start

The Dockerfile uses Python 3.12, runs as the non-root `learner` user and sets `SAMJ_DB_PATH=/data/sessions.sqlite3`. The image creates `/data` with the application user's ownership. It has not been built in this workspace: Docker CLI is present, but the Docker Desktop Linux engine was unavailable. Do not describe container operation as tested until the commands below actually pass.

```sh
docker build -t samajhcheck .
docker run --rm --name samajhcheck -p 127.0.0.1:8000:8000 -v samajhcheck-data:/data samajhcheck
```

The named volume retains SQLite data across container removal. Without a volume, data is container-local and disappears when the container is removed. A bind-mounted directory must be writable by the image's `learner` user; host UID/permission arrangements vary. Run one application instance for this prototype. Multi-instance deployment requires a shared transactional store and distributed rate limiting.

## Provider configuration and secrets

No keys belong in GitHub or frontend JavaScript. Set environment variables in the server process or hosting secret manager. `.env.example` documents variable names; the application does not automatically load `.env` files.

For PowerShell, set only values for services you actually intend to call:

```powershell
$env:SARVAM_API_KEY = 'YOUR-LOCAL-KEY'
$env:INTERPRETER_API_URL = 'https://YOUR-PROVIDER/CHAT-COMPLETIONS-ENDPOINT'
$env:INTERPRETER_API_KEY = 'YOUR-LOCAL-KEY'
$env:INTERPRETER_MODEL = 'YOUR-MODEL'
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

On macOS/Linux, export those variables before starting the process. For Docker, a locally ignored environment file can be supplied with `--env-file .env`; Docker, rather than application code, loads that file. Never commit the file. Preserve the image's writable database path when setting additional variables.

The chat adapter requires an HTTPS endpoint compatible with chat-completions JSON response format. Actual schema/model responses must be validated before relying on them. Set provider spending limits before enabling a public endpoint. The guided mode and the smoke test require no optional provider keys.

## Hosting a live link

- Bind the service to `0.0.0.0` and the port required by the host. The container command already binds port 8000 on all container interfaces.
- Serve remote microphone access through HTTPS. Ordinary remote HTTP hostnames are not a supported microphone context. Test the actual browser/device and speech provider, not just `/api/health`.
- If a reverse proxy terminates TLS, configure trusted proxy headers for that specific proxy/network. Do not blindly trust forwarded headers from every address. Confirm the same-origin check accepts the intended public origin and rejects another origin.
- Use a persistent, writable database volume if persistence is promised. Many serverless filesystems are temporary or read-only. The current SQLite layout is intended for one application instance.
- Keep credentials and session databases out of build contexts and public repositories. `.dockerignore` and `.gitignore` exclude common secret/cache/database files; inspect the actual publish list anyway.
- The app's text records expire when the server next accesses sessions after 24 hours. Do not advertise background deletion or secure forensic erasure. Speech/model vendors have separate processing policies.

After deployment, check the real health route, create and delete an anonymous session, finish a genuine spoken Hindi/Hinglish flow, and verify the final record. Ensure external users do not need a paid service account or your credentials to open the declared demo path. A live link is optional in the supplied hackathon brief; keep code, video and pitch as independently reviewable deliverables.

## Continuous integration

`.github/workflows/ci.yml` has three jobs:

1. Python 3.12 installs requirements, runs pytest, runs the original planning reference, runs the real HTTP smoke script, and checks JavaScript syntax with Node 24.
2. The Ubuntu 24.04 browser job installs the locked optional Node dependencies, uses the runner's Chrome executable, and runs browser and synthetic speech-handler regressions. The browser learning-flow harness uses a TestClient bridge; it is complemented by the separate real HTTP smoke test.
3. A Python 3.12 optional-model job installs `requirements-ml.txt` alongside the core dependencies and runs `tests/test_tutor_policy.py` against the tracked local policy checkpoint. It does not download a dataset or retrain a model in CI. Optional-model checks can skip in the core job when their dependencies are absent; this separate job supplies those dependencies explicitly.

No provider secrets are needed by CI. Workflow source has been prepared, but a successful local check is not a successful hosted Actions run. Verify the first GitHub Actions execution after pushing.

## Submission boundaries

The latest supplied screenshot lists public GitHub code that starts without keys, a public/unlisted YouTube demo no longer than three minutes, a pitch PDF, and an optional live link. Confirm the exact signed-in rules, cutoff timezone and once-only submission fields before submitting. Publishing a repository does not itself deploy the app, upload a video or submit the hackathon entry.
