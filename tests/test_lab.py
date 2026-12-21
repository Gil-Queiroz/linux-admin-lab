"""Offline fixtures never change the machine's service or disk state."""
from pathlib import Path
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Restore(unittest.TestCase):
    def scenario(self, name, code, fragment):
        result = subprocess.run([sys.executable, ROOT / "scripts/restore_drill.py",
                                 "--cenario", name], capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertIn(fragment, result.stdout)

    def test_valid(self):
        self.scenario("normal", 0, "pedidos=3 total_centavos=25750 pendentes=1")

    def test_changed_state(self):
        self.scenario("divergente", 2, "pedidos divergem")

    def test_truncated(self):
        self.scenario("truncado", 2, "REPROVADO")


class Health(unittest.TestCase):
    def probe(self, disk, services, code, fragment, warn="80"):
        with TemporaryDirectory() as folder:
            base = Path(folder)
            # Redirect only the disposable test copy to local fixtures.
            script = (ROOT / "scripts/healthcheck.sh").read_text()
            script = script.replace("/proc/", "./").replace("/run/systemd/system", "./manager")
            (base / "probe.sh").write_text(script)
            (base / "stat").write_text("cpu 100 0 0 900 0 0 0 0 0 0\n")
            (base / "uptime").write_text("600.1 300.0\n")
            (base / "meminfo").write_text("MemTotal: 1000 kB\nMemAvailable: 600 kB\n")
            if services is not None:
                (base / "manager").mkdir()
            commands = {
                "sleep": "echo 'cpu 110 0 0 990 0 0 0 0 0 0' > stat",
                "df": f"echo header; echo 'dev 100 1 99 {disk}% /'",
                "systemctl": "echo demo.service" if services else "exit 0",
            }
            for name, body in commands.items():
                path = base / name
                path.write_text("#!/bin/sh\n" + body + "\n")
                path.chmod(0o700)
            result = subprocess.run(["bash", "probe.sh"], cwd=base, text=True,
                                    env={"PATH": folder + os.pathsep + os.environ["PATH"],
                                         "WARN": warn}, capture_output=True, timeout=5)
            self.assertEqual(result.returncode, code, result.stderr + result.stdout)
            self.assertIn(fragment, result.stdout + result.stderr)

    def test_healthy(self):
        self.probe(79, 0, 0, "OK | cpu=10% memory=40% disk=79% uptime_s=600 failed_services=0")

    def test_warning_boundary(self):
        self.probe(80, 0, 1, "WARNING")

    def test_critical_boundary(self):
        self.probe(90, 0, 2, "CRITICAL")

    def test_failed_service(self):
        self.probe(40, 1, 2, "failed_services=1")

    def test_no_systemd(self):
        self.probe(40, None, 3, "UNKNOWN")

    def test_critical_beats_unknown(self):
        self.probe(95, None, 2, "CRITICAL")

    def test_bad_threshold(self):
        self.probe(10, 0, 3, "WARN < CRIT", warn="95")
