#!/usr/bin/env python3
"""Uzbek text-to-video web app powered by the Replicate API."""
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

TOKEN = os.environ.get("REPLICATE_API_TOKEN", "").strip()
MODEL = os.environ.get("REPLICATE_MODEL", "minimax/video-01").strip()
PORT = int(os.environ.get("PORT", "8000"))
API = "https://api.replicate.com/v1"
MAX_BODY = 12_000
MAX_PROMPT = 1800
PREDICTION_ID = re.compile(r"^[A-Za-z0-9_-]{1,100}$")

PAGE = r"""<!doctype html>
<html lang="uz">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#10111b">
<title>3D Video AI Studio</title>
<link rel="manifest" href="/manifest.json">
<style>
:root{color-scheme:dark;--bg:#10111b;--panel:#191b2a;--line:#30334a;--muted:#a5a8bd;--accent:#8b7cff;--accent2:#5c4be8}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 50% -20%,#30275b 0,transparent 55%),var(--bg);color:#f6f5ff;font:16px system-ui,-apple-system,Segoe UI,sans-serif}
main{width:min(760px,100%);margin:auto;padding:28px 18px 56px}
header{text-align:center;margin:8px 0 26px}header .logo{font-size:38px}h1{font-size:clamp(25px,5vw,36px);margin:5px 0}header p,.muted{color:var(--muted);line-height:1.5}
.panel{background:rgba(25,27,42,.94);border:1px solid var(--line);border-radius:20px;padding:20px;margin:16px 0;box-shadow:0 12px 35px #0003}
label{display:block;font-weight:650;margin:0 0 9px}
textarea,select{width:100%;border:1px solid var(--line);border-radius:12px;background:#111320;color:#fff;padding:13px;font:inherit}
textarea{min-height:145px;resize:vertical;line-height:1.5}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin-top:16px}
select{min-height:48px}
button{width:100%;border:0;border-radius:13px;padding:15px 18px;margin-top:18px;background:linear-gradient(110deg,var(--accent2),var(--accent));color:white;font-weight:750;font-size:16px;cursor:pointer}
button:disabled{opacity:.55;cursor:wait}
#status{margin-top:16px;color:#d4d0ff;min-height:24px;overflow-wrap:anywhere}
#output video{display:block;width:100%;border-radius:14px;margin-top:14px;background:#090a10}
a{color:#c4bbff}.notice{font-size:13px;color:var(--muted);line-height:1.55;margin-top:14px}
.pill{display:inline-block;padding:5px 10px;border-radius:99px;background:#292547;color:#d8d2ff;font-size:12px}
footer{text-align:center;color:#7f8297;font-size:12px;margin-top:25px}
@media(max-width:520px){main{padding:18px 13px 40px}.panel{padding:16px}.grid{grid-template-columns:1fr;gap:12px}}
</style></head>
<body><main>
<header><div class="logo">🎬</div><span class="pill">AI VIDEO STUDIO</span>
<h1>3D Video AI</h1><p>Matn yozing — AI yordamida video yarating.</p></header>
<section class="panel">
<label for="prompt">Video g‘oyangiz</label>
<textarea id="prompt" maxlength="1800" placeholder="Masalan: A cute robot explores a futuristic Roblox-style city at sunrise..."></textarea>
<div class="grid">
<div><label for="style">Video uslubi</label><select id="style">
<option value="cinematic 3D animation, detailed 3D characters, realistic materials, global illumination">Kinematik 3D</option>
<option value="stylized 3D cartoon animation, colorful characters, playful atmosphere">3D multfilm</option>
<option value="blocky voxel 3D game animation, colorful game world">Voxel / Roblox uslubi</option>
<option value="high quality realistic 3D animation, physically based rendering">Realistik 3D</option>
<option value="anime-inspired 3D animation, expressive characters, dramatic lighting">Anime 3D</option>
</select></div>
<div><label for="ratio">Kadr formati</label><select id="ratio">
<option value="vertical 9:16 portrait composition">9:16 — Shorts / TikTok</option>
<option value="widescreen 16:9 landscape composition">16:9 — YouTube</option>
<option value="square 1:1 composition">1:1 — Kvadrat</option>
</select></div>
<div><label for="camera">Kamera harakati</label><select id="camera">
<option value="smooth cinematic camera movement">Kinematik harakat</option>
<option value="slow camera dolly forward">Oldinga yaqinlashish</option>
<option value="smooth orbit camera movement around the subject">Aylana kamera</option>
<option value="dynamic tracking shot">Harakatni kuzatish</option>
</select></div>
<div><label for="length">Davomiylik (prompt yo‘riqnomasi)</label><select id="length">
<option value="about 5 seconds">5 soniya</option><option value="about 8 seconds">8 soniya</option>
<option value="about 10 seconds">10 soniya</option>
</select></div>
</div>
<button id="generate">✨ Video yaratish</button>
<div id="status" role="status" aria-live="polite"></div>
<div id="output"></div>
<p class="notice">Eslatma: format va davomiylik promptga yo‘riqnoma sifatida qo‘shiladi. Haqiqiy chiqish imkoniyatlari tanlangan AI modeliga bog‘liq. API provayderi video yaratish uchun haq olishi mumkin.</p>
</section>
<section class="panel"><b>Qanday ishlaydi?</b><p class="muted">1. Video g‘oyangizni yozing. 2. 3D uslub va formatni tanlang. 3. Video yaratish tugmasini bosing. Tayyor bo‘lgach, videoni ko‘rishingiz va yuklab olishingiz mumkin.</p></section>
<footer>3D Video AI Studio · API token serverda xavfsiz saqlanadi</footer>
</main>
<script>
const $=id=>document.getElementById(id);
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
function showVideo(url){
  const out=$("output"); out.replaceChildren();
  const v=document.createElement("video"); v.controls=true; v.playsInline=true; v.src=url;
  const p=document.createElement("p"); const a=document.createElement("a");
  a.href=url; a.download="ai-video.mp4"; a.textContent="⬇ Videoni yuklab olish";
  p.append(a); out.append(v,p);
}
$("generate").addEventListener("click",async()=>{
  const prompt=$("prompt").value.trim();
  if(!prompt){$("status").textContent="Avval video g‘oyasini yozing.";return;}
  const btn=$("generate");btn.disabled=true;$("output").replaceChildren();$("status").textContent="So‘rov yuborilmoqda…";
  const finalPrompt=[prompt,$("style").value,$("ratio").value,$("camera").value,$("length").value,
    "coherent motion, consistent character design, detailed environment, polished 3D render"].join(". ");
  try{
    const response=await fetch("/api/generate",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({prompt:finalPrompt})});
    const data=await response.json();if(!response.ok)throw new Error(data.error||"So‘rov bajarilmadi");
    $("status").textContent="Video yaratilmoqda… Bu bir necha daqiqa vaqt olishi mumkin.";
    for(let i=0;i<180;i++){
      await wait(4000);
      const sr=await fetch("/api/status?id="+encodeURIComponent(data.id));
      const state=await sr.json();if(!sr.ok)throw new Error(state.error||"Holatni tekshirib bo‘lmadi");
      if(state.status==="succeeded"&&state.output){$("status").textContent="✅ Video tayyor!";showVideo(state.output);return;}
      if(state.status==="failed"||state.status==="canceled")throw new Error(state.detail||"Model video yarata olmadi.");
      $("status").textContent="Jarayon: "+state.status+" · Iltimos, kuting…";
    }
    $("status").textContent="Jarayon hali tugamadi. Keyinroq qayta tekshirib ko‘ring.";
  }catch(e){$("status").textContent="Xatolik: "+e.message;}
  finally{btn.disabled=false;}
});
if("serviceWorker" in navigator){/* PWA install manifest is provided; no offline generation is claimed. */}
</script></body></html>"""


def api_request(method, path, body=None):
    req = urllib.request.Request(
        API + path,
        data=json.dumps(body).encode("utf-8") if body is not None else None,
        method=method,
        headers={"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        try:
            payload = json.loads(exc.read().decode("utf-8"))
        except Exception:
            payload = {"detail": "Replicate API HTTP " + str(exc.code)}
        return exc.code, payload
    except Exception as exc:
        return 502, {"detail": "API bilan aloqa xatosi: " + str(exc)}


class Handler(BaseHTTPRequestHandler):
    def send_bytes(self, code, content_type, data):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, code, obj):
        self.send_bytes(code, "application/json; charset=utf-8",
                        json.dumps(obj, ensure_ascii=False).encode("utf-8"))

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/":
            self.send_bytes(200, "text/html; charset=utf-8", PAGE.encode("utf-8"))
        elif parsed.path == "/manifest.json":
            manifest = {"name":"3D Video AI Studio","short_name":"3D Video AI",
                        "start_url":"/","display":"standalone","background_color":"#10111b",
                        "theme_color":"#10111b",
                        "icons":[{"src":"/icon.svg","sizes":"any","type":"image/svg+xml"}]}
            self.send_json(200, manifest)
        elif parsed.path == "/icon.svg":
            svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="22" fill="#6c5ce7"/><path d="M38 25v50l40-25z" fill="white"/></svg>'
            self.send_bytes(200, "image/svg+xml", svg.encode())
        elif parsed.path == "/api/status":
            pid = parse_qs(parsed.query).get("id", [""])[0]
            if not PREDICTION_ID.fullmatch(pid):
                return self.send_json(400, {"error":"Noto‘g‘ri video ID."})
            if not TOKEN:
                return self.send_json(500, {"error":"Serverda API token sozlanmagan."})
            code, data = api_request("GET", "/predictions/" + urllib.parse.quote(pid, safe=""))
            if code != 200:
                return self.send_json(502, {"error":data.get("detail") or data.get("error") or "API xatosi."})
            output = data.get("output")
            if isinstance(output, list):
                output = output[0] if output else None
            self.send_json(200, {"status":data.get("status"),"output":output,"detail":data.get("error")})
        else:
            self.send_json(404, {"error":"Sahifa topilmadi."})

    def do_POST(self):
        if self.path != "/api/generate":
            return self.send_json(404, {"error":"Manzil topilmadi."})
        if not TOKEN:
            return self.send_json(500, {"error":"REPLICATE_API_TOKEN server sozlamalarida kiritilmagan."})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size < 1 or size > MAX_BODY:
                return self.send_json(413, {"error":"So‘rov hajmi noto‘g‘ri."})
            body = json.loads(self.rfile.read(size).decode("utf-8"))
            prompt = str(body.get("prompt", "")).strip()
        except Exception:
            return self.send_json(400, {"error":"So‘rov formati noto‘g‘ri."})
        if not prompt:
            return self.send_json(400, {"error":"Video tavsifi bo‘sh."})
        if len(prompt) > MAX_PROMPT:
            return self.send_json(400, {"error":"Prompt juda uzun. 1800 belgigacha yozing."})
        model_path = "/models/" + MODEL + "/predictions"
        code, data = api_request("POST", model_path, {"input":{"prompt":prompt}})
        if code not in (200, 201) or not data.get("id"):
            detail = data.get("detail") or data.get("error") or "Model so‘rovni qabul qilmadi."
            return self.send_json(502, {"error":str(detail)[:500]})
        self.send_json(200, {"id":data["id"]})

    def log_message(self, fmt, *args):
        # Keep logs useful without printing secrets.
        super().log_message(fmt, *args)


if __name__ == "__main__":
    if not TOKEN:
        print("DIQQAT: REPLICATE_API_TOKEN sozlanmagan. Sayt ochiladi, lekin video yaratish ishlamaydi.")
    print("3D Video AI server: port", PORT, "| model:", MODEL)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
