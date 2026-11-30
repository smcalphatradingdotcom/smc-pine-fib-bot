#!/usr/bin/env python3
"""
SMC Alpha - Adaptive Fibonacci BUY V3.1  (Python port)
Data  : Upstox API, read-only Analytics Token (Nifty current-month FUTURES, strategy uses volume)
Alerts: Telegram, optional Make.com webhook (-> WhatsApp etc.), optional Twilio WhatsApp

Run:
    python smc_alpha_bot.py --test      # sends a test message
    python smc_alpha_bot.py --replay    # prints signals from last few days (compare with TradingView)
    python smc_alpha_bot.py             # live mode

This script ONLY sends alerts. It does not place any orders.
"""
import os, sys, time, json, math, gzip
from urllib.parse import quote
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests

# ======================= CONFIG =======================
CFG = dict(
    pivotLen=2, rr=2.0, slBuffer=5.0, maxSL=25.0, minSwing=8.0,
    minADX=16.0, volMult=1.0, minScore=3, useVolume=True,
    useDeep=True, useShallow=True, useBreakout=True, cooldown=5,
)
TIMEFRAME_MIN = int(os.getenv("TIMEFRAME_MIN", "5"))
MINTICK = 0.05
SESSION_START = 9 * 60 + 15
SESSION_END = 15 * 60
IST = ZoneInfo("Asia/Kolkata")

UPSTOX_TOKEN = os.getenv("UPSTOX_ANALYTICS_TOKEN", "")   # read-only, valid 1 year
NIFTY_FUT_KEY = os.getenv("NIFTY_FUT_KEY", "")           # optional, e.g. NSE_FO|12345

TG_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TG_CHAT = os.getenv("TELEGRAM_CHAT_ID", "")

MAKE_WEBHOOK = os.getenv("MAKE_WEBHOOK_URL", "")        # Make.com custom webhook URL

TW_SID = os.getenv("TWILIO_SID", "")
TW_TOKEN = os.getenv("TWILIO_TOKEN", "")
TW_FROM = os.getenv("TWILIO_WHATSAPP_FROM", "whatsapp:+14155238886")
TW_TO = os.getenv("TWILIO_WHATSAPP_TO", "")

# On Render, use a persistent disk path (e.g. /data/sent_alerts.json) if attached
SENT_FILE = os.getenv("SENT_FILE", "sent_alerts.json")
nan = float("nan")


def isnan(x):
    return x is None or (isinstance(x, float) and math.isnan(x))


# ======================= INDICATORS =======================
def rma(s, n):
    return s.ewm(alpha=1.0 / n, adjust=False).mean()


def add_indicators(df):
    c, h, l = df["close"], df["high"], df["low"]
    df["ema9"] = c.ewm(span=9, adjust=False).mean()
    df["ema20"] = c.ewm(span=20, adjust=False).mean()
    df["ema50"] = c.ewm(span=50, adjust=False).mean()

    d = c.diff()
    rs = rma(d.clip(lower=0), 14) / rma((-d).clip(lower=0), 14)
    df["rsi"] = 100 - 100 / (1 + rs)

    pc = c.shift(1)
    tr = pd.concat([h - l, (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    df["atr"] = rma(tr, 14)

    up = h.diff()
    down = -l.diff()
    plus_dm = np.where((up > down) & (up > 0), up, 0.0)
    minus_dm = np.where((down > up) & (down > 0), down, 0.0)
    trur = rma(tr, 14)
    df["diPlus"] = 100 * rma(pd.Series(plus_dm, index=df.index), 14) / trur
    df["diMinus"] = 100 * rma(pd.Series(minus_dm, index=df.index), 14) / trur
    s = df["diPlus"] + df["diMinus"]
    df["adx"] = 100 * rma((df["diPlus"] - df["diMinus"]).abs() / s.replace(0, 1), 14)

    df["avgVol"] = df["volume"].shift(1).rolling(20).mean()
    return df


# ======================= STRATEGY ENGINE =======================
def run_strategy(df, cfg=CFG, tf=TIMEFRAME_MIN):
    """Replays the Pine logic bar by bar. Returns list of events."""
    df = add_indicators(df.copy())
    n = len(df)
    O, H, L, C, V = [df[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume")]
    ema9, ema20, ema50 = df["ema9"].to_numpy(), df["ema20"].to_numpy(), df["ema50"].to_numpy()
    rsi, atr, adx = df["rsi"].to_numpy(), df["atr"].to_numpy(), df["adx"].to_numpy()
    dip, dim, avgVol = df["diPlus"].to_numpy(), df["diMinus"].to_numpy(), df["avgVol"].to_numpy()
    times = df.index
    open_min = (times.hour * 60 + times.minute).to_numpy()

    P = cfg["pivotLen"]
    lastLow = previousLow = impulseLow = impulseHigh = nan
    swingID = 0
    shallowBar = deepBar = None
    shallowLow = deepLow = nan
    trackedSwing = None
    obHigh = obLow = nan
    lastDisp = None
    active = False
    entry = stop = target = nan
    entryBar = None
    lastExit = None
    usedSwing = None
    activeModel = ""
    events = []

    for i in range(n):
        if i >= 2 * P:
            ctr = i - P
            if L[ctr] <= min(L[ctr - P:ctr]) and L[ctr] < min(L[ctr + 1:i + 1]):
                previousLow = lastLow
                lastLow = L[ctr]
                impulseLow = L[ctr]
                impulseHigh = max(H[i - P:i + 1])
                swingID += 1
        higherLow = (not isnan(previousLow)) and (not isnan(lastLow)) and lastLow > previousLow

        bullTrend = ((ema9[i] > ema20[i] and i >= 2 and ema20[i] > ema20[i - 2] and C[i] > ema50[i])
                     or (ema20[i] > ema50[i] and C[i] > ema20[i]))

        body = abs(C[i] - O[i])
        rng = max(H[i] - L[i], MINTICK)
        closeStrength = (C[i] - L[i]) / rng
        lowerWick = min(O[i], C[i]) - L[i]
        bullCandle = C[i] > O[i] and closeStrength >= 0.60
        bullRej = bullCandle and lowerWick >= body * 0.35
        bullMom = bullCandle and body >= atr[i] * 0.35

        volumeOK = (not cfg["useVolume"]) or ((not isnan(avgVol[i])) and V[i] > 0 and V[i] >= avgVol[i] * cfg["volMult"])

        validFib = (not isnan(impulseHigh)) and (not isnan(impulseLow)) \
            and (impulseHigh - impulseLow) >= cfg["minSwing"] and L[i] > impulseLow
        if validFib:
            fr = impulseHigh - impulseLow
            fib236 = impulseHigh - fr * 0.236
            fib500 = impulseHigh - fr * 0.500
            fib618 = impulseHigh - fr * 0.618
            fib786 = impulseHigh - fr * 0.786
        else:
            fib236 = fib500 = fib618 = fib786 = nan

        recentLow = min(L[i - 5:i]) if i >= 5 else nan
        sweep = L[i] < recentLow and C[i] > recentLow
        disp = i >= 1 and C[i] > H[i - 1] and body >= atr[i] * 0.7 and C[i - 1] < O[i - 1]
        if disp:
            obHigh, obLow, lastDisp = H[i - 1], L[i - 1], i
        obAge = (i - lastDisp) if lastDisp is not None else None
        obTouch = (obAge is not None and 0 < obAge <= 20 and L[i] <= obHigh
                   and H[i] >= obLow and C[i] > obLow)
        smcOK = sweep or obTouch or higherLow

        score = 0
        score += 1 if ema9[i] > ema20[i] else 0
        score += 1 if rsi[i] >= 50 else 0
        score += 1 if (adx[i] >= cfg["minADX"] and dip[i] > dim[i]) else 0
        score += 1 if (volumeOK and cfg["useVolume"]) else 0
        score += 1 if smcOK else 0
        scoreOK = score >= cfg["minScore"]

        shallowTouch = validFib and L[i] <= fib236 and H[i] >= fib500
        deepTouch = validFib and L[i] <= fib500 and H[i] >= fib786
        if trackedSwing is None or trackedSwing != swingID or not validFib:
            shallowBar = deepBar = None
            shallowLow = deepLow = nan
            trackedSwing = swingID
        if shallowBar is not None and i - shallowBar > 3:
            shallowBar, shallowLow = None, nan
        if deepBar is not None and i - deepBar > 3:
            deepBar, deepLow = None, nan
        if shallowTouch and shallowBar is None:
            shallowBar, shallowLow = i, L[i]
        if deepTouch and deepBar is None:
            deepBar, deepLow = i, L[i]
        if shallowBar is not None:
            shallowLow = min(shallowLow, L[i])
        if deepBar is not None:
            deepLow = min(deepLow, L[i])
        recentShallow = shallowBar is not None and i - shallowBar <= 3
        recentDeep = deepBar is not None and i - deepBar <= 3

        deepSetup = cfg["useDeep"] and validFib and bullTrend and recentDeep and C[i] > fib618 and (bullRej or bullMom)
        shallowSetup = (cfg["useShallow"] and validFib and bullTrend and recentShallow and C[i] > fib500
                        and C[i] > ema20[i] and (bullRej or bullMom))
        if i >= 6:
            res_now = max(H[i - 5:i])
            res_prev = max(H[i - 6:i - 1])
            breakout = C[i] > res_now and C[i - 1] <= res_prev
        else:
            breakout = False
        breakoutSetup = (cfg["useBreakout"] and bullTrend and higherLow and breakout and bullMom
                         and C[i] > ema9[i] and adx[i] >= cfg["minADX"] and dip[i] > dim[i])

        deepSL = deepLow - cfg["slBuffer"]
        shallowSL = shallowLow - cfg["slBuffer"]
        breakoutSL = (min(L[i - 2:i + 1]) - cfg["slBuffer"]) if i >= 2 else nan
        mx = cfg["maxSL"]
        deepOK = deepSetup and 0 < C[i] - deepSL <= mx and deepSL > 0
        shallowOK = shallowSetup and 0 < C[i] - shallowSL <= mx and shallowSL > 0
        breakoutOK = breakoutSetup and 0 < C[i] - breakoutSL <= mx and breakoutSL > 0
        setupFound = deepOK or shallowOK or breakoutOK
        if deepOK:
            setupName, proposedSL = "FIB DEEP", deepSL
        elif shallowOK:
            setupName, proposedSL = "FIB SHALLOW", shallowSL
        elif breakoutOK:
            setupName, proposedSL = "MOMENTUM BOS", breakoutSL
        else:
            setupName, proposedSL = "WAITING", nan

        tclose = times[i] + pd.Timedelta(minutes=tf)
        inSession = SESSION_START <= open_min[i] < SESSION_END
        beforeClose = (open_min[i] + tf) < SESSION_END
        cooldownOK = lastExit is None or (tclose - lastExit) >= pd.Timedelta(minutes=cfg["cooldown"])
        newSwing = usedSwing is None or swingID != usedSwing

        if (not active) and inSession and beforeClose and cooldownOK and newSwing and scoreOK and volumeOK and setupFound:
            risk = C[i] - proposedSL
            active, entry, stop = True, C[i], proposedSL
            target = entry + risk * cfg["rr"]
            entryBar, usedSwing, activeModel = i, swingID, setupName
            events.append(dict(type="BUY", bar=times[i], model=setupName, entry=entry,
                               sl=stop, target=target, score=score))

        if active and entryBar is not None and i > entryBar:
            ex = None
            if L[i] <= stop:
                ex = ("SL HIT", min(O[i], stop))
            elif H[i] >= target:
                ex = ("TARGET HIT", target)
            elif (not beforeClose) or (not inSession):
                ex = ("DAY EXIT", C[i])
            if ex:
                active = False
                lastExit = tclose
                events.append(dict(type=ex[0], bar=times[i], model=activeModel, entry=entry,
                                   exit=ex[1], points=ex[1] - entry))

        if not isnan(impulseHigh):
            if L[i] <= impulseLow:
                impulseLow = impulseHigh = nan
            else:
                impulseHigh = max(impulseHigh, H[i])

    return events


# ======================= UPSTOX DATA =======================
HIST_URL = "https://api.upstox.com/v3/historical-candle"
INSTRUMENTS_URL = "https://assets.upstox.com/market-quote/instruments/exchange/NSE.json.gz"


def find_nifty_future():
    """Current-month NIFTY futures instrument_key from the Upstox instruments file (streamed, low memory)."""
    r = requests.get(INSTRUMENTS_URL, timeout=120)
    r.raise_for_status()
    text = gzip.decompress(r.content).decode("utf-8")
    del r
    today0 = datetime.now(IST).replace(hour=0, minute=0, second=0, microsecond=0)
    min_ms = int(today0.timestamp() * 1000)
    dec = json.JSONDecoder()
    i = text.index("[") + 1
    n = len(text)
    best = None
    while i < n:
        while i < n and text[i] in " \r\n\t,":
            i += 1
        if i >= n or text[i] == "]":
            break
        obj, i = dec.raw_decode(text, i)
        if (obj.get("instrument_type") == "FUT" and obj.get("underlying_symbol") == "NIFTY"
                and obj.get("segment") == "NSE_FO" and obj.get("expiry", 0) >= min_ms):
            if best is None or obj["expiry"] < best["expiry"]:
                best = obj
    if best is None:
        raise RuntimeError("NIFTY futures not found in Upstox instruments file")
    print("Using", best.get("trading_symbol"), best["instrument_key"], flush=True)
    return best["instrument_key"]


def _get_candles(url):
    r = requests.get(url, headers={"Accept": "application/json",
                                   "Authorization": f"Bearer {UPSTOX_TOKEN}"}, timeout=20)
    if r.status_code != 200:
        raise RuntimeError(f"Upstox API {r.status_code}: {r.text[:200]}")
    return (r.json().get("data") or {}).get("candles") or []


def fetch_candles(key, tf=TIMEFRAME_MIN, days=7):
    """Past days from the historical API + today from the intraday API, closed candles only."""
    now = datetime.now(IST)
    k = quote(key, safe="")
    rows = _get_candles(f"{HIST_URL}/{k}/minutes/{tf}/"
                        f"{(now.date() - timedelta(days=1)).isoformat()}/"
                        f"{(now.date() - timedelta(days=days)).isoformat()}")
    rows += _get_candles(f"{HIST_URL}/intraday/{k}/minutes/{tf}")
    if not rows:
        return pd.DataFrame(columns=["open", "high", "low", "close", "volume"])
    idx = pd.to_datetime([r[0] for r in rows], utc=True).tz_convert(IST)
    df = pd.DataFrame({"open": [r[1] for r in rows], "high": [r[2] for r in rows],
                       "low": [r[3] for r in rows], "close": [r[4] for r in rows],
                       "volume": [r[5] for r in rows]}, index=pd.DatetimeIndex(idx))
    df = df[~df.index.duplicated(keep="last")].sort_index().astype(float)
    df = df[df.index + pd.Timedelta(minutes=tf) <= now]
    return df


# ======================= ALERTS =======================
def notify(text):
    print(text, "\n")
    if TG_TOKEN and TG_CHAT:
        try:
            requests.post(f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage",
                          data={"chat_id": TG_CHAT, "text": text}, timeout=15)
        except Exception as e:
            print("Telegram error:", e)
    if MAKE_WEBHOOK:
        try:
            requests.post(MAKE_WEBHOOK, json={"text": text}, timeout=15)
        except Exception as e:
            print("Make webhook error:", e)
    if TW_SID and TW_TOKEN and TW_TO:
        try:
            requests.post(f"https://api.twilio.com/2010-04-01/Accounts/{TW_SID}/Messages.json",
                          auth=(TW_SID, TW_TOKEN),
                          data={"From": TW_FROM, "To": TW_TO, "Body": text}, timeout=15)
        except Exception as e:
            print("WhatsApp error:", e)


def fmt(ev, tf=TIMEFRAME_MIN):
    t = (ev["bar"] + pd.Timedelta(minutes=tf)).strftime("%d %b %H:%M")
    if ev["type"] == "BUY":
        atm = int(round(ev["entry"] / 50.0) * 50)
        return (f"SMC ALPHA BUY - NIFTY\nSetup: {ev['model']}  (score {ev['score']}/5)\n"
                f"Entry: {ev['entry']:.2f}\nSL: {ev['sl']:.2f}\nTarget: {ev['target']:.2f}\n"
                f"Idea: ~{atm} CE (ATM, check strike yourself)\nTime: {t}")
    sign = "+" if ev["points"] >= 0 else ""
    return (f"SMC ALPHA {ev['type']} - NIFTY\nSetup: {ev['model']}\n"
            f"Entry: {ev['entry']:.2f}  Exit: {ev['exit']:.2f}\nPoints: {sign}{ev['points']:.2f}\nTime: {t}")


def load_sent():
    try:
        return set(json.load(open(SENT_FILE)))
    except Exception:
        return set()


def save_sent(s):
    try:
        json.dump(sorted(s)[-200:], open(SENT_FILE, "w"))
    except Exception as e:
        print("save_sent error:", e)


# ======================= MAIN =======================
def main():
    if "--test" in sys.argv:
        notify("Test message from SMC Alpha bot. Alerts working.")
        return
    sec_id = NIFTY_FUT_KEY or find_nifty_future()

    if "--replay" in sys.argv:
        df = fetch_candles(sec_id, days=int(os.getenv("REPLAY_DAYS", "10")))
        for ev in run_strategy(df):
            print(ev["bar"], ev["type"], ev.get("model"), ev.get("entry"), ev.get("sl"),
                  ev.get("target"), ev.get("points"))
        return

    if os.getenv("SEND_TEST_ON_START") == "1":      # one-off check: alert channel + Upstox data
        try:
            d0 = fetch_candles(sec_id)
            if len(d0):
                info = (f"Upstox data OK. Last closed candle: {d0.index[-1].strftime('%d %b %H:%M')} "
                        f"close {d0['close'].iloc[-1]:.2f}")
            else:
                info = "Upstox reachable, but no closed candles yet (market closed?)"
        except Exception as e:
            info = f"Upstox data FAILED: {str(e)[:150]}"
        notify("Test message from SMC Alpha bot. Alerts working.\n" + info)

    sent = load_sent()
    err_sent = False
    print(f"Bot started. Timeframe {TIMEFRAME_MIN} min. Waiting for signals...", flush=True)
    while True:
        now = datetime.now(IST)
        mins = now.hour * 60 + now.minute
        if now.weekday() >= 5 or mins < 9 * 60 or mins > 15 * 60 + 35:
            time.sleep(60)
            continue
        try:
            df = fetch_candles(sec_id)
            if len(df):
                last_bar = df.index[-1]
                for ev in run_strategy(df):
                    key = f"{ev['type']}|{ev['bar']}"
                    if ev["bar"] == last_bar and key not in sent:
                        notify(fmt(ev))
                        sent.add(key)
                        save_sent(sent)
            err_sent = False
        except Exception as e:
            print("Error:", e, flush=True)
            if not err_sent:
                notify(f"SMC Alpha bot error: {str(e)[:150]}\n(Upstox token invalid? Check UPSTOX_ANALYTICS_TOKEN.)")
                err_sent = True
        time.sleep(20)


if __name__ == "__main__":
    main()
