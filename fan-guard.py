#!/usr/bin/python3
"""Boost ThinkPad cooling before thermal throttling; otherwise use EC auto."""
import argparse
import csv
import logging
from pathlib import Path
import signal
import subprocess
import threading
import time

FAN = Path('/proc/acpi/ibm/fan')
QUERY = ('temperature.gpu,clocks_event_reasons.sw_thermal_slowdown,'
         'clocks_event_reasons.hw_thermal_slowdown')


def read_sensors():
    result = subprocess.run(
        ['/usr/bin/nvidia-smi', '--query-gpu=' + QUERY, '--format=csv,noheader,nounits'],
        capture_output=True, text=True, check=True, timeout=5)
    rows = list(csv.reader(result.stdout.strip().splitlines()))
    if not rows:
        raise ValueError('No GPU readings')
    gpu = []
    thermal = False
    for row in rows:
        temp, sw, hw = [v.strip() for v in row]
        gpu.append(float(temp))
        if sw not in ('Active', 'Not Active') or hw not in ('Active', 'Not Active'):
            raise ValueError('Unavailable thermal throttle flags')
        thermal |= sw == 'Active' or hw == 'Active'
    cpu = []
    for hwmon in Path('/sys/class/hwmon').glob('hwmon*'):
        if (hwmon / 'name').read_text().strip() == 'coretemp':
            cpu.extend(float(p.read_text()) / 1000 for p in hwmon.glob('temp*_input'))
    if not cpu or any(not 0 <= v <= 150 for v in gpu + cpu):
        raise ValueError('Missing or invalid temperature readings')
    return max(gpu), max(cpu), thermal


class Policy:
    def __init__(self):
        # Preserve cooling on startup until a full cool interval is observed.
        self.full = True
        self.cool_since = None

    def update(self, gpu, cpu, thermal, now):
        if thermal or gpu >= 80 or cpu >= 90:
            self.full = True
            self.cool_since = None
        elif gpu <= 74 and cpu <= 80:
            if self.cool_since is None:
                self.cool_since = now
            if now - self.cool_since >= 60:
                self.full = False
        else:
            self.cool_since = None
        return 'full-speed' if self.full else 'auto'

    def sensor_failure(self):
        self.full = True
        self.cool_since = None
        return 'full-speed'


def command(value):
    FAN.write_text(value + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Read sensors without changing fans')
    args = parser.parse_args()
    if args.check:
        print('gpu=%.1fC cpu=%.1fC thermal=%s' % read_sensors())
        print(FAN.read_text(), end='')
        return
    logging.basicConfig(level=logging.INFO, format='%(levelname)s %(message)s')
    stop = threading.Event()
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, lambda *_: stop.set())
    policy = Policy()
    last_mode = None
    last_error = None
    last_status = 0
    try:
        command('watchdog 30')
        while not stop.is_set():
            try:
                gpu, cpu, thermal = read_sensors()
                mode = policy.update(gpu, cpu, thermal, time.monotonic())
                status = f'gpu={gpu:.1f}C cpu={cpu:.1f}C thermal={thermal}'
                if last_error:
                    logging.info('Sensor readings recovered')
                last_error = None
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                mode = policy.sensor_failure()
                status = f'sensor error: {exc}'
                if status != last_error:
                    logging.error('%s; requesting full-speed cooling', status)
                last_error = status
            # Reassert mode in case firmware or a manual command changed it;
            # this also feeds the kernel fan safety watchdog.
            command('level ' + mode)
            now = time.monotonic()
            if mode != last_mode or now - last_status >= 60:
                logging.info('mode=%s %s', mode, status)
                last_status = now
            last_mode = mode
            stop.wait(2)
    finally:
        # EC resumes ownership on service stop, restart, or an unhandled error.
        try:
            command('level auto')
        finally:
            command('watchdog 0')


if __name__ == '__main__':
    main()
