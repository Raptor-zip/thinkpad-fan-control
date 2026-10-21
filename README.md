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

## Automatic thermal boost (optional)

`fan-guard.py` monitors NVIDIA GPU temperature and both software/hardware
thermal throttle flags, plus all Intel `coretemp` CPU readings, every two
seconds (GPU queries have a five-second timeout). It requests full speed at
GPU >= 80°C, CPU >= 90°C, or either GPU thermal throttle flag. It returns to
firmware auto only after GPU <= 74°C AND CPU <= 80°C continuously for 60 seconds.
These are conservative local policy thresholds, not manufacturer limits.
Startup and sensor failures request full speed until the same cooldown passes.

Validate without changing cooling:

```bash
python3 -m unittest -v test_fan_guard.py
python3 fan-guard.py --check
```

Install as a root-owned system service (Python 3, NVIDIA `nvidia-smi`, Intel
`coretemp`, systemd, and working ThinkPad manual fan control are required):

```bash
sudo bash install-guard.sh
journalctl -u thinkpad-fan-guard -n 20
```

The installer persists `fan_control=1` in
`/etc/modprobe.d/thinkpad-fan-guard.conf` and enables the service at boot.
If the driver is already loaded without manual control, enable it with `fan max`
first, then rerun the installer. An unsupported sensor causes full-speed cooling
and a journal error; this policy targets Intel/NVIDIA ThinkPads.

While running, the guard owns fan mode and reasserts it every two seconds,
including after resume. To resume manual use or permanently stop monitoring:

```bash
sudo systemctl disable --now thinkpad-fan-guard
fan auto
```

Normal service termination restores EC auto control. A 30-second kernel fan
safety watchdog is refreshed each iteration to provide a safe fan setting if
the process is killed or stalls. Systemd restarts failed processes. See the
[kernel fan control documentation](https://www.kernel.org/doc/html/latest/admin-guide/laptops/thinkpad-acpi.html#fan-control-and-monitoring-fan-speed-fan-enable-disable).
The guard changes cooling only; it never changes GPU power limits or workloads.
