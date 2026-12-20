"""Bounded read-only views of the persistent event journal and runit log."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

EVENTS = Path("/data/conf/BatteryGuard/events.json")
TECHNICAL = Path("/var/log/BatteryGuard/current")
MAX_TAIL = 128*1024
MAX_LINE = 900
TAI = re.compile(r"^@([0-9a-f]{24})\s+(.*)$")
_CACHE = {}

def resolve_zone(name):
    """Use Venus OS timezone, not the Linux system's /etc/localtime."""
    try:
        from zoneinfo import ZoneInfo
        if not isinstance(name,str) or not name or len(name)>100:
            raise ValueError("Invalid timezone")
        return ZoneInfo(name), name
    except (ImportError,ValueError,KeyError,OSError,TypeError):
        return timezone.utc, "UTC (Venus-Zeitzone nicht verfügbar)"

def local_date(value, zone=timezone.utc):
    try:
        dt=datetime.fromisoformat(value)
        # Journal records are UTC, always timezone-aware.
        if dt.tzinfo is None:
            dt=dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(zone).strftime("%d.%m.%Y %H:%M:%S %Z")
    except (ValueError,TypeError,OverflowError,OSError):
        return str(value or "")[:40]

def event_rows(path=EVENTS, zone=timezone.utc):
    try:
        path=Path(path)
        if path.stat().st_size>512*1024:
            raise ValueError("Journal too large")
        data=json.loads(path.read_text())
        if data.get("schema")!=1 or not isinstance(data["events"],list):
            raise ValueError("Unsupported journal")
        result={}
        for e in data["events"][-200:]:
            seq=int(e["id"])
            if not 0<=seq<10**16:
                raise ValueError("Invalid event ID")
            # Lexical ascending UID = newest event first.
            base=f"/Events/e{10**16-1-seq:016d}"
            result.update({base+"/Time":local_date(e["time"],zone),
                           base+"/Level":str(e["level"])[:16],
                           base+"/Title":str(e["title"])[:80],
                           base+"/Message":str(e["message"])[:MAX_LINE]})
        return dict(result, **{"/EventLogState":"Verfügbar" if result else "Keine Ereignisse"})
    except FileNotFoundError:
        return {"/EventLogState":"Noch kein Ereignisprotokoll"}
    except (OSError,ValueError,KeyError,TypeError,OverflowError):
        return {"/EventLogState":"Ereignisprotokoll nicht lesbar"}

def technical_rows(path=TECHNICAL, zone=timezone.utc):
    try:
        path=Path(path)
        with path.open("rb") as f:
            start=max(0,f.seek(0,2)-MAX_TAIL)
            f.seek(start)
            if start:
                f.readline()
            lines=f.read(MAX_TAIL).splitlines()[-100:]
        result={}
        for i,b in enumerate(lines):
            text=b.decode("utf-8","replace")
            match=TAI.match(text)
            date=""
            if match:
                stamp, text=match.groups()
                try:
                    date=datetime.fromtimestamp(int(stamp[:16],16)-0x400000000000000a,timezone.utc).astimezone(zone).strftime("%d.%m.%Y %H:%M:%S %Z")
                except (ValueError,OverflowError,OSError):
                    date="@"+stamp
                order=f"{(1<<96)-1-int(stamp,16):024x}"
            else:
                order=f"{9999-i:024x}"
            # Preserve identity when new log lines arrive; include identical
            # matches only once, which is fine for a diagnostic tail.
            digest=hashlib.sha256(b).hexdigest()[:16]
            base=f"/TechnicalLogs/l{order}{digest}"
            level=text.split(" ",1)[0] if text else ""
            result.update({base+"/Time":date,base+"/Level":level[:16],
                           base+"/Title":text[:68],base+"/Message":text[:MAX_LINE]})
        return dict(result, **{"/TechnicalLogState":"Verfügbar (letzte 100 Zeilen)" if result else "Keine Logzeilen"})
    except OSError:
        return {"/TechnicalLogState":"Technisches Log nicht verfügbar"}

def cached(reader,path,zone=timezone.utc):
    try:
        s=path.stat()
        signature=(s.st_ino,s.st_size,s.st_mtime_ns,zone)
    except OSError:
        signature=(None,zone)
    old=_CACHE.get(path)
    if old is None or old[0]!=signature:
        old=(signature,reader(path,zone))
        _CACHE[path]=old
    return old[1]

def views(zone=timezone.utc):
    return dict(cached(event_rows,EVENTS,zone),**cached(technical_rows,TECHNICAL,zone))
