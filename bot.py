#!/usr/bin/env python3
"""DigiAscendent Telegram bot. Token from env TELEGRAM_BOT_TOKEN. No dependencies."""
import json, os, threading, urllib.request, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
API = f"https://api.telegram.org/bot{TOKEN}/"
state = {}

MENU = {"inline_keyboard": [
    [{"text": "🌐 Website banwani hai", "callback_data": "website"}],
    [{"text": "🎬 AI Reel / Video Editing", "callback_data": "reel"}],
    [{"text": "💰 Price / Get a Quote", "callback_data": "quote"}],
    [{"text": "📁 Hamara Work", "callback_data": "work"}],
    [{"text": "🎁 Free Universal Website Prompt", "callback_data": "prompt"}],
    [{"text": "📞 Contact", "callback_data": "contact"}, {"text": "❓ FAQ", "callback_data": "faq"}],
]}

def call(method, **params):
    data = urllib.parse.urlencode({k: json.dumps(v) if isinstance(v, (dict, list)) else v for k, v in params.items()}).encode()
    with urllib.request.urlopen(API + method, data=data, timeout=35) as r:
        return json.load(r)

def send(chat, text, markup=None):
    p = {"chat_id": chat, "text": text}
    if markup: p["reply_markup"] = markup
    call("sendMessage", **p)

PROMPT = """🎁 Universal Website Prompt

Pehle blueprint bharo: business name, type, city, services, pages, WhatsApp number, colours/style.
Phir ye prompt apni AI me do:

"You are a senior full-stack web developer. Build a complete premium mobile-first business website from my blueprint. Pages: Home, About, Services, Gallery, Contact. Floating WhatsApp enquiry button, enquiry form, SEO titles, fast loading. No fake reviews or fake numbers. First show the plan and page structure, after my approval write full code file by file and tell me how to deploy."

Deploy: code GitHub par push karo. JavaScript framework hai toh Vercel, Python hai toh Railway/Render.
Debugging aur management khud run karke check karna — AI tool hai, developer tum ho. 🔥
Website banwani hai toh /quote dabao. — DigiAscendent, digiascendent.in"""

def handle(chat, text):
    s = state.get(chat)
    if s and text and not text.startswith("/"):
        steps = ["business", "city", "service", "budget", "contact"]
        s[steps[len(s) - 1]] = text
        nxt = len(s) - 1
        qs = ["Tumhara business kis type ka hai? (shop/school/coaching/other)",
              "City kaunsi hai?", "Kya banwana hai? (Website / AI Reel / Editing)",
              "Budget range kya hai?", "Apna naam aur WhatsApp number bhej do."]
        if nxt < len(qs):
            send(chat, qs[nxt]); return
        send(chat, "✅ Dhanyavaad! Tumhari requirement mil gayi:\n" +
             "\n".join(f"• {k}: {v}" for k, v in s.items() if k != "step") +
             "\n\nDigiAscendent team jald contact karegi. Tab tak channel join karo: t.me/DigiAscendent", MENU)
        del state[chat]; return
    t = (text or "").lower()
    if t.startswith("/start") or t == "menu":
        send(chat, "🙌 Welcome to DigiAscendent!\nWebsites | AI Reels | Video Editing\n🌐 digiascendent.in\n\nKya chahiye tumhe? Neeche choose karo 👇", MENU)
    elif t.startswith("/quote") or t == "quote":
        state[chat] = {"step": 0}
        send(chat, "💰 Get a Quote\nPehle batao, tumhara business kis type ka hai? (shop/school/coaching/other)")
    elif t == "website":
        send(chat, "🌐 Website Making\nHar business ko website chahiye — school, shop, coaching, sabko.\nHum premium, fast, mobile-first website banate hain WhatsApp enquiry ke saath.\nPrice kaam par depend karta hai. Quote ke liye /quote dabao.", MENU)
    elif t == "reel":
        send(chat, "🎬 AI Reels + Video Editing\nBrand ko roz content chahiye. Hum AI reels aur editing karte hain jo logon ko roke.\nSample aur price ke liye /quote dabao.", MENU)
    elif t == "work":
        send(chat, "📁 Hamara Work\n• digiascendent.in\n• kccpatna.in (Kids Career Centre, Patna)\n• someonecircle.in (Someone Circle)", MENU)
    elif t == "prompt":
        send(chat, PROMPT, MENU)
    elif t == "contact":
        send(chat, "📞 Contact\nEmail: support@digiascendent.in\nWebsite: digiascendent.in\nChannel: t.me/DigiAscendent\nTime: Mon–Sat 10 AM–8 PM", MENU)
    elif t == "faq":
        send(chat, "❓ FAQ\n• Start kaise karein? /quote dabao, requirement batao.\n• Price? Kaam par depend karta hai, pehle requirement samjhenge.\n• Views/sales ki guarantee? Nahi, hum professional online look + enquiry system dete hain.\n• Payment? Advance ke baad kaam start hota hai.", MENU)
    else:
        send(chat, "Samajh nahi aaya bro 🙏 Neeche menu se choose karo 👇", MENU)

def health():
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200); self.end_headers(); self.wfile.write(b"DigiAscendent bot running")
        def log_message(self,*a): pass
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), H).serve_forever()

def main():
    threading.Thread(target=health, daemon=True).start()
    offset = 0
    print("DigiAscendent bot running...")
    while True:
        try:
            res = call("getUpdates", offset=offset, timeout=30)
            for u in res.get("result", []):
                offset = u["update_id"] + 1
                if "message" in u:
                    handle(u["message"]["chat"]["id"], u["message"].get("text", ""))
                elif "callback_query" in u:
                    cq = u["callback_query"]
                    call("answerCallbackQuery", callback_query_id=cq["id"])
                    handle(cq["message"]["chat"]["id"], cq["data"])
        except Exception as e:
            print("error:", e)

if __name__ == "__main__":
    main()
