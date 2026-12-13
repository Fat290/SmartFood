# deploy

## Overview

One-time server preparation for Smart Food Guardian. `setup_vps.sh` turns a fresh Ubuntu VPS into a host that the GitHub Actions deploy job can log in to and run Docker Compose on. It does not start the app.

The rest of the deployment lives at the repository root: [docker-compose.prod.yml](../docker-compose.prod.yml) (the four containers), [Caddyfile](../Caddyfile) (HTTPS and routing) and the `deploy` job in [ci.yml](../.github/workflows/ci.yml). The step-by-step guide, in Vietnamese, is [README.md](./README.md). `.env.prod.example` is the template for the server's `.env`; its contents are not described here.

## Interface

- `bash setup_vps.sh "<public key line>"`, run as root on Ubuntu. The script does not check for root or for the OS. `[deploy/setup_vps.sh:header comment]`
- Argument 1, required: the whole public key as one quoted string. If it is missing or empty, the script stops before changing anything. Its format is not checked, and extra arguments are ignored, so an unquoted key is cut to its first word. `[deploy/setup_vps.sh:PUBKEY]`
- No flags or environment variables. The user name `deploy`, the folder `/home/deploy/sfg` and the 2 GB `/swapfile` are fixed. `[deploy/setup_vps.sh:adduser]` `[deploy/setup_vps.sh:install -d]` `[deploy/setup_vps.sh:fallocate]`
- On success the last line starts with `Done.` and names the next manual step: copy `.env` and `models_onnx/` to `/home/deploy/sfg`. `[deploy/setup_vps.sh:echo "Done. ..."]`
- What the deploy job relies on: it copies the compose file and the Caddyfile into `sfg/` in the login user's home, then runs `docker login` and `docker compose` without sudo. The login name comes from the `VPS_USER` secret, so that secret must be `deploy`. `[.github/workflows/ci.yml:Deploy to the VPS]` `[deploy/setup_vps.sh:usermod -aG docker]`

## Invariants

- **Stops at the first failure.** There is no rollback, so earlier changes stay in place. `[deploy/setup_vps.sh:set -euo pipefail]`
- **A repeat run with the same key is safe** after a completed run. The user, the key line and active swap are checked first; the folder and firewall commands can be repeated. `[deploy/setup_vps.sh:id deploy]` `[deploy/setup_vps.sh:grep -qxF]` `[deploy/setup_vps.sh:swapon --show]`
- **A run with a new key adds it and keeps the old one.** To revoke a key, edit `authorized_keys` by hand. `[deploy/setup_vps.sh:authorized_keys]`
- **SSH is allowed before the firewall is turned on.** Keep this order to avoid a lockout. The rule uses the `OpenSSH` profile; the script does not check which port sshd listens on. `[deploy/setup_vps.sh:ufw allow OpenSSH]` `[deploy/setup_vps.sh:ufw --force enable]`
- **Only Caddy may publish ports.** Docker's published ports bypass ufw, so the database is protected by having no `ports:` entry, not by the firewall. A unit test checks this. `[deploy/setup_vps.sh:comment above ufw allow]` `[docker-compose.prod.yml:caddy.ports]` `[frontend/src/lib/deploy.test.ts:only Caddy publishes ports]`
- **The open web ports must match Caddy's**: 80/tcp, and 443 for both TCP and UDP. `[deploy/setup_vps.sh:ufw allow 443]` `[docker-compose.prod.yml:caddy.ports]`
- **An existing `docker` command is trusted as it is.** The script does not repair or upgrade it, or check for the compose plugin that the deploy job needs. `[deploy/setup_vps.sh:command -v docker]` `[.github/workflows/ci.yml:docker compose pull]`
- **The `/etc/fstab` line is written only when swap was not yet active.** If a run stops between `swapon` and that write, a second run skips it and swap is lost at the next reboot. `[deploy/setup_vps.sh:swapon /swapfile]` `[deploy/setup_vps.sh:/etc/fstab]`

## Side Effects

- Refreshes the apt lists and installs `ca-certificates`, `curl` and `ufw`, on every run. `[deploy/setup_vps.sh:apt-get install]`
- If `docker` is missing, downloads Docker's install script and runs it as root, with no pinned version or checksum. `[deploy/setup_vps.sh:get.docker.com]`
- Creates the user `deploy` with no password login and adds it to the `docker` group. That group is in practice equal to root, so the private key controls the whole server. `[deploy/setup_vps.sh:adduser --disabled-password]` `[deploy/setup_vps.sh:usermod -aG docker]`
- Creates `/home/deploy/.ssh`, adds the key to `authorized_keys`, and sets owner and mode. `[deploy/setup_vps.sh:authorized_keys]`
- Creates `/home/deploy/sfg`, owned by `deploy`. `[deploy/setup_vps.sh:install -d]`
- Adds the three firewall rules and turns ufw on without asking. It does not reset existing rules or set the default policy. `[deploy/setup_vps.sh:ufw --force enable]`
- If no `/swapfile` swap is active, allocates and formats a 2 GB `/swapfile`, overwriting any file of that name, turns it on and adds it to `/etc/fstab`. `[deploy/setup_vps.sh:mkswap]`

## Verification

- Run from the repository root: `bash -n deploy/setup_vps.sh` (checks syntax only and changes nothing).
- The script's behaviour has no automated test. The compose file, the Caddyfile and the workflow are checked by [deploy.test.ts](../frontend/src/lib/deploy.test.ts): `cd frontend && pnpm vitest run src/lib/deploy.test.ts`.
