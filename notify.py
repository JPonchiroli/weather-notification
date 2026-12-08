import json
import os
import sys
import urllib.request

LIMIT = 50  # limiar de chuva (%), exclusivo


def decide(times, probs, start, end):
    """times: ISO 'YYYY-MM-DDTHH:00'; retorna ([(hora, prob) > LIMIT], máx da janela)."""
    hours = [(t[11:13], p) for t, p in zip(times, probs) if start <= int(t[11:13]) <= end and p is not None]
    return [(h, p) for h, p in hours if p > LIMIT], max(p for _, p in hours)


def main():
    start, end, label = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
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
    d = h["time"][0]  # 'YYYY-MM-DDT..'
    day = f"{d[8:10]}/{d[5:7]}"
    rainy, peak = decide(h["time"], h["precipitation_probability"], start, end)
    if rainy:
        msg = f"Chuva de {label}: " + ", ".join(f"{hh}h {p}%" for hh, p in rainy)
    else:
        msg = f"Sem previsão de chuva de {label} (máx {peak}%)"

    topic = os.environ.get("NTFY_TOPIC")
    if not topic:
        print(msg)  # dry-run local
        return
    req = urllib.request.Request(
        f"https://ntfy.sh/{topic}",
        data=msg.encode(),
        headers={"Title": f"Previsao de chuva - {day}"},
    )
    urllib.request.urlopen(req, timeout=30).close()


if __name__ == "__main__":
    t = [f"2026-01-01T{h:02d}:00" for h in range(24)]
    spike = lambda hr, v: [v if h == hr else 0 for h in range(24)]
    assert decide(t, spike(10, 51), 6, 11)[0] == [("10", 51)]
    assert decide(t, spike(10, 50), 6, 11)[0] == []
    assert decide(t, spike(20, 90), 12, 19)[0] == []  # fora da janela
    assert decide(t, spike(11, 80), 6, 11)[0] == [("11", 80)]  # fronteira manhã
    assert decide(t, spike(11, 80), 12, 19)[0] == []
    assert decide(t, spike(12, 80), 12, 19)[0] == [("12", 80)]  # fronteira tarde
    multi = [60 if h in (8, 9, 10) else 0 for h in range(24)]
    assert decide(t, multi, 6, 11)[0] == [("08", 60), ("09", 60), ("10", 60)]
    main()
