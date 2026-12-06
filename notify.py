import json
import os
import urllib.request

START, END, LIMIT = 7, 19, 50  # horário comercial (inclusive) e limiar de chuva (%)


def decide(times, probs):
    """times: ISO 'YYYY-MM-DDTHH:00'; retorna (vai_chover, pico, hora_do_pico)."""
    hours = [(p, t[11:13]) for t, p in zip(times, probs) if START <= int(t[11:13]) <= END and p is not None]
    peak, hour = max(hours)
    return peak > LIMIT, peak, hour


def main():
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={os.environ['LAT']}&longitude={os.environ['LON']}"
        "&hourly=precipitation_probability&timezone=America/Sao_Paulo&forecast_days=1"
    )
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            h = json.load(r)["hourly"]
    except urllib.error.HTTPError as e:
        print(f"HTTP {e.code} da open-meteo: {e.read().decode(errors='replace')}")
        print(f"LAT={os.environ['LAT']!r} LON={os.environ['LON']!r}")
        raise
    rain, peak, hour = decide(h["time"], h["precipitation_probability"])
    msg = f"Vai chover hoje (pico {peak}% às {hour}h)" if rain else f"Sem previsão de chuva hoje (máx {peak}%)"

    topic = os.environ.get("NTFY_TOPIC")
    if not topic:
        print(msg)  # dry-run local
        return
    req = urllib.request.Request(
        f"https://ntfy.sh/{topic}",
        data=msg.encode(),
        headers={"Title": "Previsao de chuva"},
    )
    urllib.request.urlopen(req, timeout=30).close()


if __name__ == "__main__":
    t = [f"2026-01-01T{h:02d}:00" for h in range(24)]
    assert decide(t, [51 if h == 10 else 0 for h in range(24)])[0] is True
    assert decide(t, [50 if h == 10 else 0 for h in range(24)])[0] is False
    assert decide(t, [90 if h == 20 else 0 for h in range(24)])[0] is False  # fora do horário
    main()
