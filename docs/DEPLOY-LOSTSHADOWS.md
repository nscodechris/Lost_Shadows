# Lost Shadows v4.0.5 — private phone testing deployment

This add-on leaves the game engine, artwork, development settings and saved games unchanged. It uses the same Azure DevOps project and host as FamilyHub and FamilySonosHub, but a separate repository and Compose project. No Docker on the laptop.

## Planned resources (check availability before use)

- Azure organization/project: `chrillemusic/FamilyHub`
- New repository: `LostShadows`
- Pipeline: `pipelines/lostshadows.yml`
- Pool/agent: `StyleLabPool` / `style-lab-agent08` on `clhq-server-1` (runs as `stylelabagent`)
- Docker Compose project: `lostshadows`
- Root: `/srv/lostshadows`; persistent SQLite `/srv/lostshadows/shared/data/db.sqlite3`
- Docker loopback: `127.0.0.1:18767` -> web container 8000
- Tailscale: dedicated HTTPS port `8444`, server DNS name discovered at setup
- Music: `/srv/lostshadows/shared/music/generated/*.mp3`, read-only inside container
- Server runtime secret: `/srv/lostshadows/shared/runtime.env`, mode 0600
- No API keys, no image or audio generation on server.

Existing FamilyHub loopback 18765 / Tailscale 443, Sonos LAN 18766, and StyleLab Nginx remain unchanged. No global Nginx changes, no Tailscale reset, no Funnel, no Docker prune.

## 1. Install files in your existing WSL checkout

Unzip this add-on into `~/projects/Lost_Shadows`. Review `git status`, then stage the listed deployment files. Ensure `game/static/game/*.webp` and `docs/battle-art-coverage.csv` are tracked in the repository. The preflight rejects missing artwork and Git LFS pointer stubs. Ensure Git LFS is installed on the self-hosted agent if the checkout uses LFS.

Create a new **empty** Azure Repos Git repository called `LostShadows` inside the existing FamilyHub project. Keep the GitHub origin unchanged. Set the additional remote, then push the current development branch; do not merge to main solely to deploy.

    git remote -v
    git remote add azure https://dev.azure.com/chrillemusic/FamilyHub/_git/LostShadows
    git push -u azure "$(git branch --show-current)"

If `azure` exists, inspect it; only change it when it is confirmed to be intended for Lost Shadows.

## 2. One-time server setup

Use your existing SSH access (the FamilyHub deploy inventory previously used server.thestylelab.se:44223). Check host identity and existing ports first:

    ssh -p 44223 stylelabagent@server.thestylelab.se
    hostname
    sudo tailscale serve status
    sudo ss -ltnp
    docker ps
    exit

The SSH account/port were recovered from prior deployment context; if access has changed, use your established admin login instead. Run the provided setup script on the actual home server. Never run it on the laptop.

    scp -P 44223 scripts/setup-lostshadows-server.sh stylelabagent@server.thestylelab.se:~/setup-lostshadows-server.sh
    ssh -t -p 44223 stylelabagent@server.thestylelab.se 'sudo bash ~/setup-lostshadows-server.sh'

The script refuses to alter an existing deployment directory or proceed if the proposed ports are occupied. Inspect existing Tailscale Serve mappings before setup too: some routes may not be visible in `ss`. It creates a distinct runtime secret and discovers the server DNS name; it does not change Tailscale.

## 3. Transfer your existing music

Do this once before preflight. Existing music never belongs in Git or the Docker image.

    scp -P 44223 private_assets/music/generated/*.mp3 stylelabagent@server.thestylelab.se:/srv/lostshadows/shared/music/generated/
    ssh -p 44223 stylelabagent@server.thestylelab.se 'chmod 644 /srv/lostshadows/shared/music/generated/*.mp3; ls /srv/lostshadows/shared/music/generated/*.mp3 | wc -l'

Expected: 31. The parent server directory is restricted to the deployment account. Check that your music license permits this private testing.

### Optional: continue your existing laptop save

Before the first deployment only, create a consistent SQLite snapshot, copy it over SSH into the private incoming directory, and install it only if the destination does not exist. This copies all local accounts and saved adventures, not just one slot. Laptop and server databases then evolve separately; playing via the server URL on both devices uses the same server save.

    python - <<'PY'
    import sqlite3, os
    from pathlib import Path
    dst = Path.home() / "lostshadows-phone.sqlite3"
    fd = os.open(dst, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    with sqlite3.connect("db.sqlite3") as a, sqlite3.connect(dst) as b:
        a.backup(b)
        assert b.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    print(dst)
    PY
    scp -P 44223 ~/lostshadows-phone.sqlite3 stylelabagent@server.thestylelab.se:/srv/lostshadows/incoming/db.sqlite3
    ssh -t -p 44223 stylelabagent@server.thestylelab.se 'sudo bash -ec "test ! -e /srv/lostshadows/shared/data/db.sqlite3; test ! -L /srv/lostshadows/shared/data/db.sqlite3; install -m 600 -o 10001 -g 10001 /srv/lostshadows/incoming/db.sqlite3 /srv/lostshadows/shared/data/db.sqlite3"; if [ $? -eq 0 ]; then rm /srv/lostshadows/incoming/db.sqlite3; else exit 1; fi'

Do not repeat this after a deployment. Remove the local transfer snapshot when no longer needed (it contains private save/account information). If skipped, the deploy creates an empty database; create a game account in the browser.

## 4. Azure pipeline

FamilyHub project > Pipelines > New pipeline > Azure Repos Git > LostShadows > Existing Azure Pipelines YAML file > select current branch and `/pipelines/lostshadows.yml`.

Authorize the existing pool if Azure prompts. No new variable group or SSH service connection is required because the agent runs on the target server; the runtime secret lives on that server. Restrict permission to edit/run this deployment pipeline and use trusted branches only; Docker access is privileged. Do not authorize untrusted PRs.

Run first with:
- productionAction = preflight
- productionApproval = NOT-APPROVED

Expected `PREFLIGHT PASS: production service, database, Tailscale and other projects unchanged.` Preflight does build a new Docker image, pulls base images if needed, and uses temporary containers; it does not start or migrate the live application. It runs Python engine and Django tests, two JavaScript suites, production checks, a disposable DB migration and four production tests. Verify the logs.

Then run same branch/commit with:
- productionAction = deploy
- productionApproval = DEPLOY-LOSTSHADOWS

This reruns preflight (no need to manually manage candidate artifacts), stops only the Lost Shadows web container if present, takes an integrity-checked backup, migrates, seeds idempotently and starts the candidate. Verify `DEPLOY PASS`. The game is not yet reachable from the phone until the next step.

## 5. Private HTTPS access

On the server inspect `sudo tailscale serve status` and confirm no existing mapping on HTTPS port 8444, and that Funnel is not enabled there. Then add only the new port:

    sudo tailscale serve --bg --https=8444 http://127.0.0.1:18767
    sudo tailscale serve status

Verify the FamilyHub 443 route is still present. Use the actual URL printed by Tailscale (expected https://clhq-server-1.tail7a6b3f.ts.net:8444/). Do not use the laptop's Tailscale hostname. The setup script configures Django's exact server hostname and HTTPS origin.

On iPhone: enable Tailscale, open URL in Safari, log in, rotate landscape. Tap Enable music (iOS requires a gesture). Optionally Share > Add to Home Screen. This is a private web app, not an App Store build or offline PWA. Verify login, image hotspots, battle and reward screens, music and autosave.

To remove only this route, after confirming the port belongs to Lost Shadows:
    sudo tailscale serve --https=8444 off
Never use `tailscale serve reset` on this shared host.

## 6. Routine updates and rollback

Push code, run preflight, then deploy. All database files and music stay in shared paths. Docker images are tagged per Azure build ID; release metadata is kept in `/srv/lostshadows/releases/` with `current` and `previous` symlinks. No automatic cleanup; monitor disk usage and retain the current and previous image and backups.

If migration fails before the new web process starts, restore the stopped-data backup and restart the previous release. If candidate health fails after it might have accepted requests, stop it and retain the current DB: never automatically discard new writes. Inspect logs and use guarded rollback:

- productionAction = rollback
- productionApproval = ROLLBACK-LOSTSHADOWS

Rollback does not rebuild or restore data. It stops only Lost Shadows, backs up the latest DB and verifies that the previous image understands the current migrations. If compatible, it recreates the previous image using the latest DB; otherwise refuses and restarts the current release. This guards schema compatibility, not all possible state-format changes. Keep backups for manual recovery.

Inspect from home server:
    cd /srv/lostshadows
    docker compose -p lostshadows --env-file current/release.env -f current/compose.yaml ps
    docker compose -p lostshadows --env-file current/release.env -f current/compose.yaml logs --tail 100 web
    curl -fsS http://127.0.0.1:18767/healthz/

The live deployment and actual iPhone browser still require local verification. This package was built against recovered v4.0.5 source; the exact FamilyHub YAML was not available. The prior FamilyHub/Sonos deployment logs established the topology, agent and isolation pattern.
