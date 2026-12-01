#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Vitor Mattos
# SPDX-License-Identifier: AGPL-3.0-or-later
# Run only inside a clean, dedicated, disposable Linux VM before ANY live WEC job.
# Does not replace an independent hypervisor/VPC egress policy.
set -euo pipefail
if (( EUID != 0 )); then echo 'root is required for VM firewall provisioning' >&2; exit 1; fi
resolver="${1:?Specify approved public IPv4 DNS resolver}"
if ! [[ "$resolver" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
 echo 'IPv4 DNS resolver required; IPv6 is deliberately disabled' >&2; exit 1
fi
python3 - "$resolver" <<'PY'
import ipaddress, sys
ip = ipaddress.ip_address(sys.argv[1])
if not isinstance(ip, ipaddress.IPv4Address) or not ip.is_global:
    raise SystemExit('DNS resolver must be a public IPv4 address')
PY
command -v nft >/dev/null
# nft applies the transaction atomically. Egress is DROP by default, and
# private/reserved destinations are denied even if HTTP/HTTPS is used.
nft -f - <<NFT
table inet wec273 {
 set denied_v4 {
  type ipv4_addr
  flags interval
  elements = { 0.0.0.0/8, 10.0.0.0/8, 100.64.0.0/10, 127.0.0.0/8,
    169.254.0.0/16, 168.63.129.16/32, 172.16.0.0/12, 192.0.0.0/24, 192.0.2.0/24,
    192.88.99.0/24, 192.168.0.0/16, 198.18.0.0/15,
    198.51.100.0/24, 203.0.113.0/24, 224.0.0.0/4, 240.0.0.0/4 }
 }
 chain outbound {
  type filter hook output priority -150; policy drop;
  meta nfproto ipv6 drop
  ip daddr @denied_v4 drop
  oifname "lo" drop
  ct state established,related accept
  ip daddr $resolver udp dport 53 accept
  ip daddr $resolver tcp dport 53 accept
  meta l4proto tcp tcp dport { 80, 443 } ct state new accept
 }
}
NFT
# Both the VM kernel firewall and the independent network boundary must be
# attested prior to live work; this script intentionally does not start WEC.
nft list table inet wec273
