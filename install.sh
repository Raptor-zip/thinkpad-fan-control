#!/usr/bin/env bash
set -euo pipefail

install_dir="${HOME}/.local/bin"
mkdir -p "$install_dir"
install -m 755 "$(dirname "$0")/fan" "$install_dir/fan"

echo "Installed: $install_dir/fan"
case ":$PATH:" in
  *":$install_dir:"*) ;;
  *) echo "Add $install_dir to PATH to run 'fan' from anywhere." ;;
esac
