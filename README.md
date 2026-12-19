# BatteryGuardGui v0.1 – optional GUI-v1 package

This optional graphical extension is separate from the BatteryGuard core.
A firmware-dependent GUI patch must not prevent the core from being restored
by SetupHelper after a Venus OS update.

Target: Venus OS v3.67, SetupHelper v9.4, GUI v1. Install BatteryGuard v0.30
first, verify that it runs in debug mode, then install BatteryGuardGui.
The package itself does not change ESS parameters. Its controls change
only the existing /Settings/BatteryGuard parameters, which the tested
BatteryGuard service reads. The read-only status service exposes
com.victronenergy.batteryguard, not com.victronenergy.battery.*. No
battery capacity or top-level battery SOC is published.

Menu: Settings > Battery Guard, immediately after ESS.
SetupHelper owns the patch and additional menu pages. The patch only
adds the BatteryGuard submenu; it is anchored far from SetupHelper's
Package manager submenu. The patch was applied and reversed against the
user-supplied PageSettings.qml and context was checked on a copy without
the existing Package manager addition.

## Repository
Create a public GitHub repository named BatteryGuardGui, branch main.
Upload all files and directories in this folder to the repo root, retaining
.gitattributes and executable modes for all shell scripts.

    git add -A
    git update-index --chmod=+x setup services/BatteryGuardStatus/run services/BatteryGuardStatus/log/run
    git commit -m "Add optional BatteryGuard GUI v0.1"
    git push -u origin main

PackageManager: BatteryGuardGui / Micha854 / main, then Download and Install.
Accept the GUI restart if requested; it is not the same as a firmware reboot.

## Verify on the Pi

    svstat /service/BatteryGuard
    svstat /service/BatteryGuardStatus
    cat /run/BatteryGuard/status.json
    tail -n 20 /var/log/BatteryGuardStatus/current
    dbus -y com.victronenergy.batteryguard /Status GetValue
    dbus -y com.victronenergy.settings /Settings/BatteryGuard/DebugMode GetValue

The last value must be 1 before testing a setting in the menu. The GUI
must show the actual status, current SOCs and ESS limit. If heartbeats
are missing, stale or the guard process is not running, the status
service reports unavailable instead of displaying an old healthy state.

If the GUI menu does not load, inspect PackageManager logs. Never force
conflict resolution that removes SetupHelper. Uninstall ONLY BatteryGuardGui
in PackageManager; if the console is unusable, run /data/BatteryGuardGui/setup
interactively via SSH and choose uninstall. This leaves BatteryGuard core
and its persisted settings untouched. Verify the GUI and protection service
after any firmware update.

## Limits
The original SOC-based safety logic and its limitations remain unchanged.
The ESS discharge limit has no effect during a grid failure. A software
script cannot prevent direct current between parallel batteries and does
not replace BMS protection. The interface does not add cell-voltage control.
A previously active guard is not released just by toggling DebugMode or
Enabled. It still requires the recovery conditions.

The QML files have been authored against the native controls shown in
the supplied v3.67 configuration. They have not been loaded in the actual
GX GUI yet; Qt/Victron runtime and SetupHelper installation/uninstallation
must be tested on-device. Firmware compatibility beyond the supplied
v3.67 menu context is not guaranteed. If a patch fails after a firmware
update, keep the core installed and repair or uninstall only the GUI.
