#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
if (( EUID != 0 )); then
  echo 'Run this installer as root.' >&2
  exit 1
fi
modprobe thinkpad_acpi fan_control=1
if [[ "$(< /sys/module/thinkpad_acpi/parameters/fan_control)" != Y ]]; then
  echo 'Manual fan control is disabled. Enable fan_control=1 and reboot first.' >&2
  exit 1
fi
install -d -m 755 /usr/local/lib/thinkpad-fan-control
install -m 644 fan-guard.py /usr/local/lib/thinkpad-fan-control/fan-guard.py
install -m 644 thinkpad-fan-guard.service /etc/systemd/system/thinkpad-fan-guard.service
printf 'options thinkpad_acpi fan_control=1\n' > /etc/modprobe.d/thinkpad-fan-guard.conf
systemctl daemon-reload
systemctl enable thinkpad-fan-guard.service
systemctl restart thinkpad-fan-guard.service
systemctl --no-pager status thinkpad-fan-guard.service
