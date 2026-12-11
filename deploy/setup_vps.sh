#!/usr/bin/env bash
# One-time set-up of a fresh Ubuntu VPS for Smart Food Guardian (deploy-5.0). Run as root:
#   bash setup_vps.sh "ssh-ed25519 AAAA... sfg-deploy"
# Installs Docker, makes user "deploy" (the one GitHub Actions logs in as) with that public key, opens only
# SSH / HTTP / HTTPS in the firewall, adds 2 GB of swap and creates ~/sfg. Safe to run twice.
set -euo pipefail
PUBKEY="${1:?pass the public key (contents of sfg_deploy.pub) as the first argument}"

apt-get update
apt-get install -y ca-certificates curl ufw
command -v docker >/dev/null || curl -fsSL https://get.docker.com | sh

id deploy >/dev/null 2>&1 || adduser --disabled-password --gecos "" deploy
usermod -aG docker deploy
install -d -m 700 -o deploy -g deploy /home/deploy/.ssh
grep -qxF "$PUBKEY" /home/deploy/.ssh/authorized_keys 2>/dev/null || echo "$PUBKEY" >> /home/deploy/.ssh/authorized_keys
chown deploy:deploy /home/deploy/.ssh/authorized_keys
chmod 600 /home/deploy/.ssh/authorized_keys
install -d -o deploy -g deploy /home/deploy/sfg

# Docker publishes only Caddy's 80/443; Postgres has no published port, so ufw's Docker bypass does not expose it
ufw allow OpenSSH
ufw allow 80/tcp
ufw allow 443
ufw --force enable

# Measured peak about 1.3 GB (2026-12-09); swap keeps a 2 GB plan alive through a deploy, when two images overlap
if ! swapon --show | grep -q /swapfile; then
  fallocate -l 2G /swapfile
  chmod 600 /swapfile
  mkswap /swapfile
  swapon /swapfile
  grep -q '^/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

echo "Done. Next: copy .env and models_onnx/ to /home/deploy/sfg (deploy/README.md)."
