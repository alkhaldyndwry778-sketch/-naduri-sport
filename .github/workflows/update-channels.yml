import json
import os
import sys
from datetime import datetime, timezone

FILE_PATH = "channels.json"

def load_data():
    if not os.path.exists(FILE_PATH):
        return {"updated_at": "", "channels": []}
    with open(FILE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(data):
    data["updated_at"] = datetime.now(timezone.utc).isoformat()
    with open(FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def detect_type(url: str) -> str:
    low = url.lower()
    if ".mpd" in low:
        return "mpd"
    return "m3u8"

def main():
    action = os.environ.get("ACTION", "").strip().lower()
    name = os.environ.get("CHANNEL_NAME", "").strip()
    server = os.environ.get("SERVER_NUM", "1").strip()
    url = os.environ.get("STREAM_URL", "").strip()

    data = load_data()
    channels = data.get("channels", [])

    if action == "add":
        if not name or not url:
            print("Missing name or url", file=sys.stderr)
            sys.exit(1)
        stream_type = detect_type(url)
        replaced = False
        for ch in channels:
            if ch.get("name") == name:
                servers = ch.setdefault("servers", {})
                servers[str(server)] = {"url": url, "type": stream_type}
                replaced = True
                break
        if not replaced:
            channels.append({
                "name": name,
                "servers": {
                    str(server): {"url": url, "type": stream_type}
                }
            })
        data["channels"] = channels
        save_data(data)
        print(f"Added/Updated: {name} [Server {server}]")

    elif action == "del":
        if not name:
            print("Missing name", file=sys.stderr)
            sys.exit(1)
        if os.environ.get("SERVER_NUM", "").strip():
            for ch in channels:
                if ch.get("name") == name:
                    ch.get("servers", {}).pop(str(server), None)
        else:
            channels = [ch for ch in channels if ch.get("name") != name]
        data["channels"] = channels
        save_data(data)
        print(f"Deleted: {name}")

    else:
        print(f"Unknown action: {action}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
