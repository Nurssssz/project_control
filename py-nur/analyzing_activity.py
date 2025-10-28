import json
from collections import defaultdict
import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

LOG_FILE = "activity_log.json"


def read_activity_log():
    """Read JSON lines and summarize app usage and averages."""
    try:
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            records = [json.loads(line) for line in f if line.strip()]
    except FileNotFoundError:
        return None

    if not records:
        return None

    app_time = defaultdict(int)
    cpu_values, idle_values, battery_values = [], [], []

    for record in records:
        app = record["active_app"]
        if app:
            app_time[app] += 1
        cpu_values.append(record["cpu"])
        idle_values.append(record["idle_time"])
        if record["battery"]["percent"] is not None:
            battery_values.append(record["battery"]["percent"])

    return {
        "apps": app_time,
        "avg_cpu": sum(cpu_values) / len(cpu_values),
        "avg_idle": sum(idle_values) / len(idle_values),
        "avg_battery": sum(battery_values) / len(battery_values)
    }


def update_view():
    data = read_activity_log()
    if not data:
        output_label.configure(text="No data found. Run the tracker first.", text_color="red")
        return

    apps = data["apps"]
    summary = (
        "📊 Activity Summary\n\n" +
        "\n".join(f"• {app}: {t} sec" for app, t in sorted(apps.items(), key=lambda x: -x[1])) +
        f"\n\n💻 CPU: {data['avg_cpu']:.1f}%"
        f"\n💤 Idle: {data['avg_idle']:.1f} sec"
        f"\n🔋 Battery: {data['avg_battery']:.1f}%"
    )
    output_label.configure(text=summary, text_color="white")

    # Chart
    fig.clear()
    ax = fig.add_subplot(111)
    ax.bar(apps.keys(), apps.values(), color="#3498db")
    ax.set_title("App Usage Time", color="white")
    ax.set_xlabel("Applications", color="white")
    ax.set_ylabel("Seconds", color="white")
    ax.tick_params(colors="white")
    ax.set_facecolor("#2b2b2b")
    fig.patch.set_facecolor("#2b2b2b")
    canvas.draw()


# === GUI Setup ===
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("Activity Analytics")
app.geometry("850x650")

ctk.CTkLabel(app, text="🧠 Activity Analytics Dashboard",
             font=("SF Pro Display", 24, "bold")).pack(pady=15)

ctk.CTkButton(app, text="🔄 Refresh Data", command=update_view).pack(pady=10)

output_label = ctk.CTkLabel(app, text="Press 'Refresh Data' to load analytics",
                            font=("SF Mono", 16), justify="left")
output_label.pack(pady=15)

fig = plt.Figure(figsize=(7.5, 3), facecolor="#2b2b2b")
canvas = FigureCanvasTkAgg(fig, master=app)
canvas.get_tk_widget().pack(fill="both", expand=True, pady=10)

update_view()
app.mainloop()
