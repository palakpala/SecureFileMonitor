def generate_report():
    try:
        with open("logs.txt", "r") as f:
            logs = f.readlines()

        logs = [l for l in logs if l.strip() != ""]

        total_events = len(logs)
        alerts = [l for l in logs if "⚠️" in l or "🚨" in l or "🔐" in l]

        print("\n==============================")
        print("📊 FINAL AUDIT REPORT")
        print("==============================")
        print(f"📁 Total Events : {total_events}")
        print(f"🚨 Total Alerts : {len(alerts)}")

        print("\n🔍 ALERT DETAILS:")
        for alert in alerts:
            print(alert.strip())

    except FileNotFoundError:
        print("❌ No logs found.")