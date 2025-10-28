import time
import json
import psutil
from datetime import datetime
from Quartz import (
    CGWindowListCopyWindowInfo,
    kCGWindowListOptionOnScreenOnly,
    kCGNullWindowID
)

LOG_FILE = "activity_log.json"


def get_active_app():
    """Return the name of the currently active app."""
    windows = CGWindowListCopyWindowInfo(kCGWindowListOptionOnScreenOnly, kCGNullWindowID)
    for win in windows:
        if win.get("kCGWindowLayer") == 0:
            return win.get("kCGWindowOwnerName")
    return None


def get_idle_time():
    """Return user idle time (in seconds)."""
    import subprocess
    result = subprocess.run(['ioreg', '-c', 'IOHIDSystem'], stdout=subprocess.PIPE, text=True)
    for line in result.stdout.splitlines():
        if "HIDIdleTime" in line:
            ns = int(line.split('=')[-1].strip())
            return ns / 1_000_000_000
    return 0


def get_battery():
    """Return battery percentage and charging status."""
    battery = psutil.sensors_battery()
    if not battery:
        return {"percent": None, "plugged": None}
    return {"percent": battery.percent, "plugged": battery.power_plugged}


def main():
    print("📊 Tracking started — press Ctrl+C to stop.\n")

    stats = {}
    current_app = None
    start_time = time.time()

    try:
        while True:
            app = get_active_app()
            if app != current_app:
                end_time = time.time()
                if current_app:
                    duration = end_time - start_time
                    stats[current_app] = stats.get(current_app, 0) + duration
                    print(f"{current_app}: +{duration:.1f} sec")

                current_app = app
                start_time = end_time

            entry = {
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "active_app": app,
                "cpu": psutil.cpu_percent(interval=1),
                "idle_time": round(get_idle_time(), 1),
                "battery": get_battery()
            }

            # Append to log
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")

    except KeyboardInterrupt:
        print("\n💾 Saving summary...")
        with open("summary.json", "w", encoding="utf-8") as f:
            json.dump(stats, f, indent=2)
        print("✅ Done — activity_log.json and summary.json saved.")


if __name__ == "__main__":
    main()
