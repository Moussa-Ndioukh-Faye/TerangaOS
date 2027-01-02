#!/bin/bash
# TérangaOS — vérifie les réglages de performance réseau/mémoire.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
f="config/includes.chroot/etc/sysctl.d/99-terangaos.conf"
test -s "$f"

for k in \
  vm.swappiness \
  vm.vfs_cache_pressure \
  vm.page-cluster \
  vm.watermark_boost_factor \
  net.core.default_qdisc \
  net.ipv4.tcp_congestion_control \
  net.ipv4.tcp_mtu_probing \
  net.core.somaxconn \
  net.ipv4.tcp_fastopen \
  net.ipv4.tcp_slow_start_after_idle \
  net.core.rmem_max \
  net.core.wmem_max \
  net.ipv4.tcp_rmem \
  net.ipv4.tcp_wmem; do
  grep -Eq "^${k}[[:space:]]*=" "$f" || { echo "Réglage sysctl manquant : $k"; exit 1; }
done

grep -Eq '^net\.core\.default_qdisc[[:space:]]*=[[:space:]]*fq$' "$f" || { echo "qdisc fq attendu"; exit 1; }
grep -Eq '^net\.ipv4\.tcp_congestion_control[[:space:]]*=[[:space:]]*bbr$' "$f" || { echo "tcp BBR attendu"; exit 1; }
grep -Eq '^net\.ipv4\.tcp_mtu_probing[[:space:]]*=[[:space:]]*1$' "$f" || { echo "MTU probing attendu"; exit 1; }
grep -Eq '^vm\.swappiness[[:space:]]*=[[:space:]]*100$' "$f" || { echo "swappiness=100 attendu (zram)"; exit 1; }

echo "[TEST] Réglages perf sysctl : OK"
