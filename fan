#!/usr/bin/env bash
set -euo pipefail

FAN=/proc/acpi/ibm/fan

usage() {
  cat <<'EOF'
Usage: fan {max|auto|status}

  max     Run the fan at full speed
  auto    Restore firmware-controlled automatic fan speed
  status  Show the current fan state and speed
EOF
}

status() {
  if [[ ! -r "$FAN" ]]; then
    echo "Error: ThinkPad fan interface not found at $FAN" >&2
    echo "This tool requires Linux, thinkpad_acpi, and a supported ThinkPad." >&2
    exit 1
  fi
  cat "$FAN"
}

case "${1:-}" in
  status)
    status
    ;;
  max|auto)
    if (( EUID != 0 )); then
      exec sudo -- "$0" "$1"
    fi

    # Manual control is normally disabled again after reboot. Reload the
    # driver with fan_control enabled only when required.
    if [[ ! -r /sys/module/thinkpad_acpi/parameters/fan_control ]] ||
       [[ "$(< /sys/module/thinkpad_acpi/parameters/fan_control)" != Y ]]; then
      modprobe -r thinkpad_acpi
      modprobe thinkpad_acpi fan_control=1
    fi

    if [[ "$1" == max ]]; then
      printf 'level full-speed\n' > "$FAN"
    else
      printf 'level auto\n' > "$FAN"
    fi
    sleep 2
    status
    ;;
  -h|--help)
    usage
    ;;
  *)
    usage >&2
    exit 2
    ;;
esac
