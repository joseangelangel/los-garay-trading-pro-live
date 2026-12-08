import os, json
from dotenv import load_dotenv
from datetime import datetime, timezone
from flask import Flask, request, jsonify, send_from_directory

load_dotenv()
import requests

app = Flask(__name__, static_folder="static")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "CAMBIA_ESTA_CLAVE")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
MAX_RISK_PCT = float(os.getenv("MAX_RISK_PCT", "1"))
MAX_DAILY_LOSS_PCT = float(os.getenv("MAX_DAILY_LOSS_PCT", "2"))
STATE_FILE = "state.json"

def load_state():
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"signals": [], "day": "", "daily_pnl": 0.0}

def save_state(s):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)

def telegram_send(message):
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        return False, "Telegram no configurado"
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    try:
        r = requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": message}, timeout=12)
        r.raise_for_status()
        return True, "enviado"
    except requests.RequestException as e:
        app.logger.exception("Telegram error")
        return False, str(e)

@app.get("/")
def home():
    return send_from_directory("static", "index.html")

@app.get("/health")
def health():
    return jsonify(ok=True, app="LOS GARAY TRADING PRO LIVE")

@app.get("/api/signals")
def signals():
    return jsonify(load_state().get("signals", [])[-30:][::-1])

@app.post("/webhook")
def webhook():
    data = request.get_json(silent=True) or {}
    if data.get("secret") != WEBHOOK_SECRET:
        return jsonify(ok=False, error="Clave incorrecta"), 401

    side = str(data.get("side", "WAIT")).upper()
    if side not in ("BUY", "SELL", "WAIT"):
        return jsonify(ok=False, error="Señal inválida"), 400

    symbol = str(data.get("symbol", "N/D"))[:20]
    timeframe = str(data.get("timeframe", "N/D"))[:10]
    price = float(data.get("price", 0) or 0)
    atr = float(data.get("atr", 0) or 0)
    confidence = int(float(data.get("confidence", 0) or 0))
    # Solo señal/alerta. Nunca envía órdenes al bróker.
    stop = price - 1.5 * atr if side == "BUY" else price + 1.5 * atr
    target = price + 3 * atr if side == "BUY" else price - 3 * atr
    if side == "WAIT":
        stop = target = 0

    today = datetime.now(timezone.utc).date().isoformat()
    state = load_state()
    if state.get("day") != today:
        state["day"], state["daily_pnl"] = today, 0.0

    risk_note = f"Riesgo máximo configurado: {MAX_RISK_PCT:.2f}% por operación; límite diario: {MAX_DAILY_LOSS_PCT:.2f}%."
    status = "ESPERAR" if side == "WAIT" else ("POSIBLE COMPRA" if side == "BUY" else "POSIBLE VENTA")
    item = {
        "time": datetime.now(timezone.utc).isoformat(),
        "symbol": symbol, "timeframe": timeframe, "side": side,
        "status": status, "price": price, "stop": stop, "target": target,
        "confidence": confidence, "risk_note": risk_note
    }
    state.setdefault("signals", []).append(item)
    state["signals"] = state["signals"][-100:]
    save_state(state)

    msg = (f"📡 LOS GARAY TRADING PRO LIVE\n{status}\n"
           f"Activo: {symbol} | Temporalidad: {timeframe}\n"
           f"Precio: {price:.4f}\n")
    if side != "WAIT":
        msg += f"Stop Loss estimado: {stop:.4f}\nTake Profit estimado: {target:.4f}\n"
    msg += f"Filtro técnico: {confidence}/100\n{risk_note}\n⚠️ Señal informativa; confirma antes de actuar."
    ok, detail = telegram_send(msg)
    return jsonify(ok=True, telegram_sent=ok, telegram_detail=detail, signal=item)

@app.post("/api/test-telegram")
def test_telegram():
    ok, detail = telegram_send("✅ LOS GARAY TRADING PRO LIVE: prueba de notificaciones.")
    return jsonify(ok=ok, detail=detail), (200 if ok else 400)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8080")))
