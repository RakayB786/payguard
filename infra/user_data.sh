#!/bin/bash
# PayGuard server setup: runs once, as root, on the server's first boot.
# Everything it prints is saved to /var/log/payguard-setup.log
set -euxo pipefail
exec > /var/log/payguard-setup.log 2>&1

# 1. Install Docker (includes Docker Compose)
curl -fsSL https://get.docker.com | sh

# 2. Download PayGuard from GitHub
apt-get install -y git
git clone https://github.com/RakayB786/payguard.git /opt/payguard

# 3. Build and start all four containers
cd /opt/payguard
docker compose up -d --build

echo "PayGuard setup complete"