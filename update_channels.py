import json
import os
from pathlib import Path


def load_json(path: Path, default):
    if not path.exists():
        return default
    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return default
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return default


def save_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def get_payload() -> dict:
    raw = os.environ.get("PAYLOAD_JSON", "").strip()
    data = {}
    if raw and raw.lower() != "null":
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                data = parsed
        except json.JSONDecodeError:
            pass

    def pick(key: str, env_key: str, default: str = "") -> str:
        val = data.get(key)
        if val is not None and str(val).strip() != "":
            return str(val).strip()
        return os.environ.get(env_key, default).strip()

    return {
        "action": pick("action", "ACTION", "add").lower(),
        "package": pick("package", "PACKAGE", "عامة"),
        "channel_name": pick("channel_name", "CHANNEL_NAME", ""),
        "server_num": pick("server_num", "SERVER_NUM", "1"),
        "stream_url": pick("stream_url", "STREAM_URL", ""),
        "series_name": pick("series_name", "SERIES_NAME", ""),
        "category": pick("category", "CATEGORY", "arabic"),
        "episode": pick("episode", "EPISODE", ""),
        "teams": pick("teams", "TEAMS", ""),
        "league": pick("league", "LEAGUE", ""),
        "time_baghdad": pick("time_baghdad", "TIME_BAGHDAD", ""),
        "theme_name": pick("theme_name", "THEME_NAME", ""),
        "accent_color": pick("accent_color", "ACCENT_COLOR", ""),
        "bg_color": pick("bg_color", "BG_COLOR", ""),
        "text": pick("text", "TICKER_TEXT", ""),
        "channel_url": pick("channel_url", "CHANNEL_URL", ""),
        "dev_handle": pick("dev_handle", "DEV_HANDLE", ""),
    }


def normalize_channels_data(raw) -> dict:
    if isinstance(raw, dict) and isinstance(raw.get("channels"), list):
        return raw
    if isinstance(raw, list):
        return {"channels": raw}
    return {"channels": []}


def find_channel(channels: list, name: str):
    target = name.strip().lower()
    for ch in channels:
        if str(ch.get("name", "")).strip().lower() == target:
            return ch
    return None


def main() -> None:
    p = get_payload()
    action = p["action"]

    channels_path = Path("channels.json")
    series_path = Path("series.json")
    matches_path = Path("matches.json")
    theme_path = Path("theme.json")
    meta_path = Path("meta.json")

    channels_doc = normalize_channels_data(load_json(channels_path, {"channels": []}))
    channels = channels_doc["channels"]

    if action in ("add", "add_channel", "update"):
        name = p["channel_name"]
        if not name:
            print("Missing channel_name for add")
            return
        ch = find_channel(channels, name)
        if ch is None:
            ch = {"name": name, "package": p["package"] or "عامة", "servers": {}}
            channels.append(ch)
        elif p["package"]:
            ch["package"] = p["package"]
        servers = ch.setdefault("servers", {})
        if not isinstance(servers, dict):
            servers = {}
            ch["servers"] = servers
        if p["stream_url"]:
            servers[str(p["server_num"] or "1")] = p["stream_url"]
        save_json(channels_path, channels_doc)

    elif action in ("add_server", "server"):
        name = p["channel_name"]
        if not name:
            print("Missing channel_name for add_server")
            return
        ch = find_channel(channels, name)
        if ch is None:
            ch = {"name": name, "package": p["package"] or "عامة", "servers": {}}
            channels.append(ch)
        servers = ch.setdefault("servers", {})
        if not isinstance(servers, dict):
            servers = {}
            ch["servers"] = servers
        servers[str(p["server_num"] or "1")] = p["stream_url"]
        save_json(channels_path, channels_doc)

    elif action in ("del", "delete", "remove"):
        name = p["channel_name"]
        if not name:
            print("Missing channel_name for del")
            return
        target = name.strip().lower()
        channels_doc["channels"] = [
            ch for ch in channels if str(ch.get("name", "")).strip().lower() != target
        ]
        save_json(channels_path, channels_doc)

    elif action in ("move_package", "set_package"):
        ch = find_channel(channels, p["channel_name"])
        if ch is not None and p["package"]:
            ch["package"] = p["package"]
            save_json(channels_path, channels_doc)

    elif action == "add_series":
        series_doc = load_json(series_path, {"series": []})
        items = series_doc.setdefault("series", [])
        items.append({
            "name": p["series_name"],
            "category": p["category"] or "arabic",
            "episode": p["episode"],
            "url": p["stream_url"],
        })
        save_json(series_path, series_doc)

    elif action == "add_match":
        matches_doc = load_json(matches_path, {"matches": []})
        items = matches_doc.setdefault("matches", [])
        items.append({
            "teams": p["teams"],
            "league": p["league"],
            "time_baghdad": p["time_baghdad"],
            "url": p["stream_url"],
        })
        save_json(matches_path, matches_doc)

    elif action == "set_theme":
        theme_doc = load_json(theme_path, {})
        for k, pk in (("theme_name", "theme_name"), ("accent_color", "accent_color"), ("bg_color", "bg_color")):
            if p[pk]:
                theme_doc[k] = p[pk]
        save_json(theme_path, theme_doc)

    elif action == "set_ticker":
        meta_doc = load_json(meta_path, {})
        meta_doc["ticker"] = p["text"]
        save_json(meta_path, meta_doc)

    elif action == "set_links":
        meta_doc = load_json(meta_path, {})
        if p["channel_url"]:
            meta_doc["channel_url"] = p["channel_url"]
        if p["dev_handle"]:
            meta_doc["dev_handle"] = p["dev_handle"]
        save_json(meta_path, meta_doc)

    else:
        print(f"Unknown action: {action}, keeping existing files")
        if not channels_path.exists():
            save_json(channels_path, channels_doc)

    print(f"OK: {action}")


if __name__ == "__main__":
    main()
