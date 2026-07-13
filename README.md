# ThinkPad Fan Control

A tiny command-line tool for switching a supported Lenovo ThinkPad fan between
full speed and the normal firmware-controlled automatic mode on Linux.

## Requirements

- Linux with the `thinkpad_acpi` kernel module
- A supported Lenovo ThinkPad
- `sudo` and `modprobe`

This tool is ThinkPad-specific. It does not support arbitrary laptops or
vendor-specific fan interfaces from Dell, HP, ASUS, and others.

## Install

```bash
git clone https://github.com/Raptor-zip/thinkpad-fan-control.git
cd thinkpad-fan-control
./install.sh
```

The installer copies `fan` to `~/.local/bin/fan`. Most Linux desktop
distributions already include that directory in `PATH`.

## Usage

```bash
fan max      # Full speed
fan auto     # Restore automatic firmware control
fan status   # Show fan speed and control mode
```

`max` and `auto` request administrator authentication. `status` does not.
The script enables the kernel module's manual-control option when needed, so it
continues to work after a reboot without permanently changing module settings.

The kernel reports full-speed mode as `level: disengaged`; this is expected and
means the embedded controller's automatic regulation is disengaged.

## Safety

Always return to automatic mode when full speed is no longer needed:

```bash
fan auto
```

If the script is interrupted or behaves unexpectedly, rebooting normally
restores the default driver configuration and firmware fan control.

## License

MIT
