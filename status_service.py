#!/usr/bin/env python3
"""Read-only GUI status bridge. Does not read/write the ESS control interface."""
import json
import logging
import math
import os
import re
from pathlib import Path
import sys
import time
from log_views import views, local_date, resolve_zone
from datetime import timezone

SERVICE = "com.victronenergy.batteryguard"
SOURCE = Path("/run/BatteryGuard/status.json")
VRM_SOURCE = Path("/run/BatteryGuard/vrm.json")
VELIB = "/opt/victronenergy/dbus-systemcalc-py/ext/velib_python"
LOG = logging.getLogger("BatteryGuardStatus")

def unavailable():
    return {
        "/Connected": 0, "/Status": "Status nicht verfügbar",
        "/Detail": "Keine aktuellen Daten vom Schutzdienst",
        "/GuardActive": None, "/Simulated": None,
        "/Pylontech/Soc": None, "/Daly/Soc": None,
        "/SocDifference": None, "/Version": None,
        "/BatteryCount": 0, "/MonitoredCount": 0, "/PhysicalMonitoredCount": 0,
        "/GridStatus": "Unbekannt", "/ProtectionReason": "", "/LastProtection": "",
        "/EventLogState": "Nicht verfügbar", "/TechnicalLogState": "Nicht verfügbar",
        "/ManualReleaseReady": 0, "/ManualReleaseResult": "", "/PreviousLimit": None,
        "/TimeZone": "Unbekannt",
        "/Vrm/Status": "Statusdienst nicht verfügbar",
        "/Vrm/Registered": 0, "/Vrm/State": None,
    }

def valid_soc(value):
    try:
        n = float(value)
        return n if math.isfinite(n) and 0 <= n <= 100 else None
    except (ValueError,TypeError):
        return None

def interpret(data, now, pid_alive, zone=timezone.utc):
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
        elif raw == "MANUAL RELEASED":
            label = "Manuell freigegeben"
        elif raw == "DISABLED":
            label = "Deaktiviert"
        else:
            label = "Unbekannt – Log prüfen"
        # Dynamic list: do not infer monitor state for unknown or excluded rows.
        rows = data.get("batteries", [])
        if not isinstance(rows,list) or len(rows)>128:
            return unavailable()
        out = unavailable()
        out.update({"/Connected":1,"/Status":label,"/Detail":raw,
                    "/GuardActive":int(active),"/Simulated":int(simulated),
                    "/Version":str(data["version"])})
        out["/GridStatus"]={"grid":"Netz verbunden","generator":"Generator verbunden",
            "shore":"Landstrom verbunden","ac":"AC-Eingang verbunden",
            "island":"AC getrennt / Inselbetrieb","lost":"Netzverlust / AC getrennt"
            }.get(data.get("grid"),"Unbekannt")
        out["/ProtectionReason"]=str(data.get("reason",""))[:600]
        out["/LastProtection"]=local_date(data.get("last_protection",""),zone)
        out["/ManualReleaseReady"]=int(active and data.get("manual_ready") is True)
        out["/ManualReleaseResult"]=str(data.get("manual_result",""))[:300]
        previous=data.get("previous_limit")
        if active and isinstance(previous,(int,float)) and math.isfinite(previous) and (previous==-1 or 0<=previous<=300000):
            out["/PreviousLimit"]=previous
        monitored=[]
        count=0
        physical=0
        seen=set()
        aliases={}
        for row in rows:
            key=row["id"]
            if not isinstance(key,str) or not re.fullmatch(r"b[0-9a-f]{24}|candidate[0-9]+",key) or key in seen:
                return unavailable()
            seen.add(key)
            base="/Batteries/"+key
            soc=valid_soc(row.get("soc"))
            eligible=row.get("eligible") is True
            enabled=eligible and row.get("enabled") is True
            virtual=row.get("virtual") is True
            authorized=row.get("authorized") is True if virtual else eligible
            available=row.get("state")=="available"
            if enabled:
                count+=1
                if not virtual:
                    physical+=1
                if soc is not None:
                    monitored.append(soc)
            state={"available":"Verbunden","missing":"Nicht verfügbar",
                   "ambiguous":"Mehrdeutige Kennung","excluded":"Kennung nicht eindeutig"}.get(row.get("state"),"Unbekannt")
            out.update({base+"/Name":str(row["name"]),base+"/Soc":soc,
                        base+"/Eligible":int(eligible),base+"/Enabled":int(enabled),
                        base+"/Virtual":int(virtual),base+"/Authorized":int(authorized),
                        base+"/Available":int(available),
                        base+"/State":state,base+"/Service":str(row.get("service","")),
                        base+"/Product":str(row.get("product",""))})
            if row.get("legacy") in ("Pylontech","Daly"):
                aliases[row["legacy"]]=soc
        out["/BatteryCount"]=len(rows)
        out["/MonitoredCount"]=count
        out["/PhysicalMonitoredCount"]=physical
        out["/SocDifference"]=max(monitored)-min(monitored) if len(monitored)>=2 else None
        # Older status snapshots are identified separately; do not make
        # their old fixed controls appear valid in the new devices page.
        if "batteries" not in data:
            p=valid_soc(data["socs"].get("Pylontech"))
            d=valid_soc(data["socs"].get("Daly"))
            out["/Status"]="Core-Update erforderlich"
            out["/Pylontech/Soc"]=p
            out["/Daly/Soc"]=d
            out["/SocDifference"]=abs(p-d) if p is not None and d is not None else None
        else:
            out["/Pylontech/Soc"]=aliases.get("Pylontech")
            out["/Daly/Soc"]=aliases.get("Daly")
        return out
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

def snapshot(zone=timezone.utc):
    try:
        return interpret(json.loads(SOURCE.read_text()),time.monotonic(),
                         guard_process_alive,zone)
    except (OSError,ValueError):
        return unavailable()

def vrm_values(path=VRM_SOURCE, now=None, pid_alive=None):
    unavailable_values={"/Vrm/Status":"VRM-Statusdienst nicht verfügbar",
                        "/Vrm/Registered":0,"/Vrm/State":None}
    try:
        data=json.loads(Path(path).read_text())
        if data.get("schema")!=1:
            return unavailable_values
        pid=data["pid"]
        if type(pid) is not int or pid<1:
            return unavailable_values
        if pid_alive is None:
            args=Path(f"/proc/{pid}/cmdline").read_bytes().split(b"\0")
            alive=b"/data/BatteryGuard/batteryguard_vrm.py" in args
        else:
            alive=pid_alive(pid)
        age=(time.monotonic() if now is None else now)-float(data["monotonic"])
        if not alive or not math.isfinite(age) or age<0 or age>20:
            return unavailable_values
        state=data.get("state")
        registered=data.get("registered") is True
        return {"/Vrm/Status":str(data["detail"])[:300],
                "/Vrm/Registered":int(registered),
                "/Vrm/State":state if registered and type(state) is int and state in (0,1) else None}
    except (OSError,ValueError,TypeError,AttributeError,KeyError,OverflowError):
        return unavailable_values

def main():
    import dbus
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
        "/Mgmt/ProcessVersion": "v0.23",
        "/Mgmt/Connection": "Local BatteryGuard status",
        "/DeviceInstance": 0,
        "/ProductId": 0,
        "/ProductName": "BatteryGuard GUI status",
        "/FirmwareVersion": "v0.23",
        "/HardwareVersion": "N/A",
    }.items():
        svc.add_path(path, value, writeable=False)
    for path,value in unavailable().items():
        svc.add_path(path,value,writeable=False)
    svc.register()
    LOG.info("Read-only status service started")
    dynamic_keys=set()
    settings_bus=dbus.SystemBus()
    zone=timezone.utc
    zone_label="UTC (Venus-Zeitzone nicht verfügbar)"
    last_zone_check=float("-inf")
    def update():
        nonlocal dynamic_keys,zone,zone_label,last_zone_check
        try:
            now=time.monotonic()
            if now-last_zone_check>=15:
                last_zone_check=now
                try:
                    item=settings_bus.get_object("com.victronenergy.settings","/Settings/System/TimeZone",introspect=False)
                    tz=item.GetValue(dbus_interface="com.victronenergy.BusItem",timeout=1)
                    zone,zone_label=resolve_zone(str(tz))
                except Exception:
                    zone,zone_label=resolve_zone(None)
            values=snapshot(zone)
            values["/TimeZone"]=zone_label
            # Log views remain available even if the core heartbeat is stale.
            values.update(views(zone))
            values.update(vrm_values())
            next_keys={"/".join(path.split("/")[:3]) for path in values
                       if path.startswith(("/Batteries/","/Events/","/TechnicalLogs/"))}
            # The root ItemsChanged signal informs the GUI table model about
            # added/removed paths; all exported paths are read-only.
            with svc as batch:
                for key in dynamic_keys-next_keys:
                    batch.del_tree(key)
                for path,value in values.items():
                    if path not in svc:
                        batch.add_path(path,value,writeable=False)
                    else:
                        batch[path]=value
            dynamic_keys=next_keys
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
