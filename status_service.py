#!/usr/bin/env python3
"""Read-only GUI status bridge. Does not read/write the ESS control interface."""
import json
import logging
import math
import os
from pathlib import Path
import sys
import time

SERVICE = "com.victronenergy.batteryguard"
SOURCE = Path("/run/BatteryGuard/status.json")
VELIB = "/opt/victronenergy/dbus-systemcalc-py/ext/velib_python"
LOG = logging.getLogger("BatteryGuardStatus")

def unavailable():
    return {
        "/Connected": 0, "/Status": "Status nicht verfügbar",
        "/Detail": "Keine aktuellen Daten vom Schutzdienst",
        "/GuardActive": None, "/Simulated": None,
        "/Pylontech/Soc": None, "/Daly/Soc": None,
        "/SocDifference": None, "/Version": None,
    }

def valid_soc(value):
    try:
        n = float(value)
        return n if math.isfinite(n) and 0 <= n <= 100 else None
    except (ValueError,TypeError):
        return None

def interpret(data, now, pid_alive):
    try:
        if data["schema"] != 1 or not pid_alive(int(data["pid"])):
            return unavailable()
        age = now - float(data["monotonic"])
        timeout = max(20,min(60,int(data["interval"])) + 15)
        if not math.isfinite(age) or age < 0 or age > timeout:
            return unavailable()
        raw = str(data["status"])
        active = data["guard_active"] is True
        simulated = data["simulated"] is True
        if raw.startswith("ERROR"):
            label = "Fehler – Log prüfen"
        elif raw.startswith("WARNING"):
            label = "Warnung – Log prüfen"
        elif active:
            label = "Schutz aktiv"
            if "recovery " in raw:
                label = "Wiederfreigabe " + raw.rsplit("recovery ",1)[-1]
        elif simulated or raw.startswith("SIMULATION"):
            label = "Simulation"
        elif raw == "DEBUG: NORMAL":
            label = "Debug – Normalbetrieb"
        elif raw == "NORMAL" or raw == "RELEASED":
            label = "Normalbetrieb"
        elif raw == "DISABLED":
            label = "Deaktiviert"
        else:
            label = "Unbekannt – Log prüfen"
        p = valid_soc(data["socs"].get("Pylontech"))
        d = valid_soc(data["socs"].get("Daly"))
        return {
            "/Connected": 1, "/Status": label, "/Detail": raw,
            "/GuardActive": int(active), "/Simulated": int(simulated),
            "/Pylontech/Soc": p, "/Daly/Soc": d,
            "/SocDifference": abs(p-d) if p is not None and d is not None else None,
            "/Version": str(data["version"]),
        }
    except (KeyError,ValueError,TypeError,AttributeError,OverflowError):
        return unavailable()

def guard_process_alive(pid):
    if pid < 1:
        return False
    try:
        args = Path(f"/proc/{pid}/cmdline").read_bytes().split(b"\0")
        return b"/data/BatteryGuard/battery_guard.py" in args
    except OSError:
        return False

def snapshot():
    try:
        return interpret(json.loads(SOURCE.read_text()),time.monotonic(),
                         guard_process_alive)
    except (OSError,ValueError):
        return unavailable()

def main():
    from dbus.mainloop.glib import DBusGMainLoop
    from gi.repository import GLib
    sys.path.insert(0, VELIB)
    from vedbus import VeDbusService
    logging.basicConfig(level=logging.INFO,format="%(levelname)s %(message)s")
    DBusGMainLoop(set_as_default=True)
    svc = VeDbusService(SERVICE,register=False)
    # Own non-battery service; no battery class or top-level SOC is exported.
    for path, value in {
        "/Mgmt/ProcessName": __file__,
        "/Mgmt/ProcessVersion": "v0.1",
        "/Mgmt/Connection": "Local BatteryGuard status",
        "/DeviceInstance": 0,
        "/ProductId": 0,
        "/ProductName": "BatteryGuard GUI status",
        "/FirmwareVersion": "v0.1",
        "/HardwareVersion": "N/A",
    }.items():
        svc.add_path(path, value, writeable=False)
    for path,value in unavailable().items():
        svc.add_path(path,value,writeable=False)
    svc.register()
    LOG.info("Read-only status service started")
    def update():
        try:
            for path,value in snapshot().items():
                svc[path] = value
        except Exception:
            LOG.exception("Status publishing failed")
            # Exit and let supervisor restart rather than silently freezing
            # published values.
            loop.quit()
            return False
        return True
    loop = GLib.MainLoop()
    GLib.timeout_add_seconds(1,update)
    update()
    loop.run()

if __name__ == "__main__":
    main()
