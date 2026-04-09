#!/usr/bin/env python3
"""BTC Narrative Decay Monitor — 15-min polling, Slack alerts, CSV logging.
Usage:  SLACK_WEBHOOK_URL=https://hooks.slack.com/... python3 btc_monitor.py
Deps:   pip install requests feedparser
"""
import csv, os, time, datetime, requests, feedparser
from pathlib import Path

SLACK      = os.getenv("SLACK_WEBHOOK_URL", "")
LOG        = Path("narrative_log.csv")
INTERVAL   = 900                        # 15 minutes
BTC_LEVELS = [69_500, 72_000, 74_000, 76_000]
OIL_LOW, OIL_HIGH = 95, 110
SCORE_LINES = [7, 3, 0, -3, -7]

# ── Data fetchers ─────────────────────────────────────────────────────────────

def btc_data():
    k = requests.get("https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval=1h&limit=2", timeout=10).json()
    price = float(k[-1][4])
    h1 = (float(k[-1][4]) - float(k[-2][4])) / float(k[-2][4]) * 100
    return price, h1

def funding_rate():
    r = requests.get("https://fapi.binance.com/fapi/v1/fundingRate?symbol=BTCUSDT&limit=1", timeout=10).json()
    return float(r[0]["fundingRate"]) * 100

def oil_data():
    h = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"}
    r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/CL=F?interval=1h&range=2d", headers=h, timeout=15).json()
    closes = [x for x in r["chart"]["result"][0]["indicators"]["quote"][0]["close"] if x]
    pct = (closes[-1] - closes[-2]) / closes[-2] * 100 if len(closes) > 1 else 0.0
    return closes[-1], pct

def news_sentiment():
    POS = {"ceasefire","peace","deal","agreement","calm","resolve","open","end","withdraw"}
    NEG = {"attack","strike","war","conflict","tension","crisis","threat","block","escalat","close"}
    pos = neg = 0
    cutoff = datetime.datetime.utcnow() - datetime.timedelta(hours=2)
    for q in ["Iran+ceasefire", "Hormuz", "Islamabad+talks"]:
        feed = feedparser.parse(f"https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en")
        for e in feed.entries:
            try:    pub = datetime.datetime(*e.published_parsed[:6])
            except: continue
            if pub < cutoff: continue
            txt = (e.title + " " + e.get("summary", "")).lower()
            pos += sum(w in txt for w in POS)
            neg += sum(w in txt for w in NEG)
    return pos, neg

# ── Scoring ───────────────────────────────────────────────────────────────────
# BTC 1H momentum (-3…+3) | Oil level (-3…+3, low=bullish) |
# Funding rate (-2…+2, crowded longs=decay) | News net (-2…+2)

def calc_score(h1, oil, fund, pos, neg):
    s  = (3 if h1>=2 else 2 if h1>=1 else 1 if h1>=0 else -1 if h1>=-1 else -2 if h1>=-2 else -3)
    s += (3 if oil<90 else 2 if oil<95 else 1 if oil<100 else -1 if oil<105 else -2 if oil<110 else -3)
    s += (-2 if fund>0.05 else -1 if fund>0.02 else 1 if fund>-0.02 else 0 if fund>-0.05 else 2)
    net = pos - neg
    s += (2 if net>=3 else 1 if net>=1 else -1 if net<=-1 else -2 if net<=-3 else 0)
    return max(-10, min(10, s))

def get_signal(sc):
    return "BUY" if sc>=7 else "HOLD" if sc>=3 else "DECAY" if sc>=-3 else "HEDGE" if sc>=-7 else "FLATTEN"

def get_action(sc, btc):
    if sc >= 7:  return f"Long BTC on Hyperliquid — target ${btc*1.03:,.0f}, stop ${btc*0.98:,.0f}"
    if sc >= 3:  return "Hold longs, tighten stops to -1.5%"
    if sc >= 0:  return "Reduce to 50% position, watch for re-entry"
    if sc >= -3: return "Close remaining longs, move to cash/stables"
    if sc >= -7: return "Hedge 25% short on Hyperliquid or buy puts"
    return "Flatten ALL BTC exposure on Hyperliquid immediately"

# ── Alert & log ───────────────────────────────────────────────────────────────

def slack_send(sc, btc, oil, trigger, sig, act):
    em  = "🟢" if sc >= 3 else "🟡" if sc >= -3 else "🔴"
    msg = (f"🎯 NARRATIVE SCORE: {sc:+d}/10 {em}\n"
           f"Signal: *{sig}*\n"
           f"BTC: ${btc:,.0f} | Oil: ${oil:.2f}\n"
           f"Trigger: {trigger}\n"
           f"Suggested action: {act}")
    print(f"\n[ALERT] {msg}\n")
    if SLACK:
        requests.post(SLACK, json={"text": msg}, timeout=10)

def log_row(ts, sc, btc, oil, fund, pos, neg):
    hdr = not LOG.exists()
    with open(LOG, "a", newline="") as f:
        w = csv.writer(f)
        if hdr: w.writerow(["timestamp","score","btc","oil","funding_pct","pos_news","neg_news"])
        w.writerow([ts, sc, f"{btc:.2f}", f"{oil:.2f}", f"{fund:.4f}", pos, neg])

def find_triggers(sc, prev_sc, btc, prev_btc, oil, pos, neg):
    t = []
    if abs(sc - prev_sc) > 2:          t.append(f"Score moved {prev_sc:+d}→{sc:+d}")
    for th in SCORE_LINES:
        if min(prev_sc,sc) <= th <= max(prev_sc,sc) and prev_sc != sc:
            t.append(f"Score crossed {th:+d}")
    for lv in BTC_LEVELS:
        if min(prev_btc,btc) <= lv <= max(prev_btc,btc) and prev_btc:
            t.append(f"BTC crossed ${lv:,}")
    if oil < OIL_LOW:  t.append(f"Oil below ${OIL_LOW} (${oil:.2f})")
    if oil > OIL_HIGH: t.append(f"Oil above ${OIL_HIGH} (${oil:.2f})")
    if pos + neg > 0:  t.append(f"Iran/Islamabad headline (last 2H) +{pos}/-{neg}")
    return t

# ── Main loop ─────────────────────────────────────────────────────────────────

def main():
    print("BTC Narrative Decay Monitor started  (Ctrl+C to stop)")
    print(f"Logging to: {LOG.resolve()}")
    if not SLACK: print("⚠  SLACK_WEBHOOK_URL not set — alerts printed only")
    prev_sc = prev_btc = 0

    while True:
        try:
            ts           = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
            btc, h1      = btc_data()
            fund         = funding_rate()
            oil, _       = oil_data()
            pos, neg     = news_sentiment()
            sc           = calc_score(h1, oil, fund, pos, neg)

            log_row(ts, sc, btc, oil, fund, pos, neg)
            print(f"[{ts}] Score={sc:+d}  BTC=${btc:,.0f} ({h1:+.2f}%)  Oil=${oil:.2f}  Fund={fund:.4f}%  News+{pos}/-{neg}")

            trigs = find_triggers(sc, prev_sc, btc, prev_btc, oil, pos, neg)
            if trigs:
                slack_send(sc, btc, oil, " | ".join(trigs), get_signal(sc), get_action(sc, btc))
            prev_sc, prev_btc = sc, btc

        except Exception as exc:
            print(f"[ERROR {datetime.datetime.utcnow():%H:%M:%S}] {exc}")

        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()
