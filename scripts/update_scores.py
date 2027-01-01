#!/usr/bin/env python3
"""Refresh the public Red Court scores cache without exposing the API key."""
import json
import os
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

KEY = os.environ.get("API_SPORTS_KEY", "").strip()
TZ = "Europe/Madrid"
TODAY = datetime.now(ZoneInfo(TZ)).date().isoformat()
OUT = Path("data/events.json")


def get_json(base_url, endpoint, params):
    query = urllib.parse.urlencode(params)
    request = urllib.request.Request(
        f"{base_url}/{endpoint}?{query}",
        headers={"x-apisports-key": KEY, "Accept": "application/json"},
        method="GET",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def football_event(item):
    fixture = item.get("fixture") or {}
    teams = item.get("teams") or {}
    goals = item.get("goals") or {}
    league = item.get("league") or {}
    status = fixture.get("status") or {}
    home, away = teams.get("home") or {}, teams.get("away") or {}
    return {
        "id": str(fixture.get("id", "")),
        "sport": "football",
        "competition": league.get("name"),
        "competitionLogo": league.get("logo"),
        "country": league.get("country"),
        "startTime": fixture.get("date"),
        "timestamp": fixture.get("timestamp"),
        "statusShort": status.get("short"),
        "status": status.get("long"),
        "elapsed": status.get("elapsed"),
        "period": None,
        "clock": None,
        "homeName": home.get("name"),
        "homeLogo": home.get("logo"),
        "awayName": away.get("name"),
        "awayLogo": away.get("logo"),
        "homeScore": goals.get("home"),
        "awayScore": goals.get("away"),
    }


def basketball_event(item):
    game = item.get("game") or {}
    league = item.get("league") or {}
    teams = item.get("teams") or {}
    scores = item.get("scores") or {}
    status = game.get("status") or {}
    home, away = teams.get("home") or {}, teams.get("away") or {}
    home_scores = scores.get("home") or {}
    away_scores = scores.get("away") or {}
    return {
        "id": str(game.get("id", "")),
        "sport": "basketball",
        "competition": league.get("name"),
        "competitionLogo": league.get("logo"),
        "country": (item.get("country") or {}).get("name"),
        "startTime": game.get("date"),
        "timestamp": game.get("timestamp"),
        "statusShort": status.get("short"),
        "status": status.get("long"),
        "elapsed": None,
        "period": status.get("short"),
        "clock": status.get("timer"),
        "homeName": home.get("name"),
        "homeLogo": home.get("logo"),
        "awayName": away.get("name"),
        "awayLogo": away.get("logo"),
        "homeScore": home_scores.get("total"),
        "awayScore": away_scores.get("total"),
        "homePeriods": [home_scores.get(k) for k in ("quarter_1", "quarter_2", "quarter_3", "quarter_4", "over_time")],
        "awayPeriods": [away_scores.get(k) for k in ("quarter_1", "quarter_2", "quarter_3", "quarter_4", "over_time")],
    }


def fetch_sport(label, base, endpoint, mapper):
    try:
        payload = get_json(base, endpoint, {"date": TODAY, "timezone": TZ})
        api_errors = payload.get("errors") or []
        if api_errors:
            return [], {"sport": label, "message": str(api_errors)}
        return [mapper(x) for x in (payload.get("response") or [])], None
    except Exception as exc:
        # Keep the error useful without ever printing request headers or secrets.
        return [], {"sport": label, "message": str(exc)[:300]}


def main():
    if not KEY:
        raise SystemExit("Missing API_SPORTS_KEY repository secret")

    football, football_error = fetch_sport(
        "football", "https://v3.football.api-sports.io", "fixtures", football_event
    )
    basketball, basketball_error = fetch_sport(
        "basketball", "https://v1.basketball.api-sports.io", "games", basketball_event
    )

    result = {
        "app": "Red Court",
        "date": TODAY,
        "timezone": TZ,
        "updatedAt": datetime.now(ZoneInfo(TZ)).isoformat(),
        "events": football + basketball,
        "sources": {
            "football": {"ok": football_error is None, "count": len(football)},
            "basketball": {"ok": basketball_error is None, "count": len(basketball)},
        },
        "errors": [e for e in (football_error, basketball_error) if e],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Cache generated: football={len(football)}, basketball={len(basketball)}")
    if result["errors"]:
        print("One or more sports APIs returned an error; see data/events.json.")


if __name__ == "__main__":
    main()
