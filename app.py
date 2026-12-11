import os
from flask import Flask, request, render_template_string, jsonify
import requests, time

app = Flask(__name__)
REPLICATE_API_TOKEN = os.environ.get("REPLICATE_API_TOKEN", "")

HTML = """
<!DOCTYPE html>
<html>
<head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Celestine AI - Text To Video</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:Arial;background:linear-gradient(180deg,#1a0033,#000);color:white;text-align:center;padding:15px}h1{color:#ffcc00;font-size:30px}.card{background:#222;border:2px solid #ffcc00;border-radius:20px;padding:18px;max-width:600px;margin:auto}textarea,select{width:100%;padding:14px;border-radius:12px;border:none;font-size:16px;margin:8px 0}.btn{width:100%;background:#ffcc00;color:black;padding:16px;border:none;border-radius:12px;font-size:19px;font-weight:bold}.ideas{display:flex;gap:8px;flex-wrap:wrap;justify-content:center;margin:10px 0}.ideas button{background:#444;color:white;border:none;padding:8px 12px;border-radius:20px}video{width:100%;border-radius:15px;margin-top:15px;display:none}#status{color:#00ff88;font-weight:bold}#loader{display:none;margin:15px auto;border:6px solid #333;border-top:6px solid #ffcc00;border-radius:50%;width:50px;height:50px;animation:spin 1s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}.download{display:none;background:#00cc66;color:white;padding:14px;border-radius:12px;text-decoration:none;font-weight:bold;margin-top:10px}
</style></head>
<body><h1>🔥 CELESTINE AI 🔥</h1><p>Type anything, I go turn am to VIDEO ✨</p>
<div class="card">
<textarea id="prompt" rows="3" placeholder="E.g. A boy dancing in Lagos at sunset"></textarea>
<div class="ideas"><button onclick="setP('A boy dancing in Lagos, sunset, cinematic')">🕺 Dancing</button><button onclick="setP('A cat wearing sunglasses, funny')">😹 Funny Cat</button><button onclick="setP('A superhero flying over Lagos')">🦸 Superhero</button></div>
<select id="style"><option value="cinematic, high quality">🎬 Cinematic</option><option value="cartoon, anime">🎨 Cartoon</option><option value="realistic, 4k">📷 Realistic</option></select>
<button class="btn" onclick="generate()">🎬 GENERATE VIDEO</button><div id="loader"></div><p id="status"></p><video id="v" controls></video><a id="dl" class="download" download="celestine-video.mp4">⬇️ DOWNLOAD VIDEO</a>
</div><p style="color:#888;font-size:13px">CELESTINE SHOP • celestinebugi@gmail.com • 07011175105, 09113203752</p>
<script>
function setP(t){document.getElementById('prompt').value=t;}
async function generate(){let p=document.getElementById('prompt').value;let s=document.getElementById('style').value;if(!p){alert("Type video first!");return;}document.getElementById('loader').style.display='block';document.getElementById('status').innerText="Generating... wait 1-2 mins... 🔥";let r=await fetch('/generate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt:p+", "+s})});let d=await r.json();document.getElementById('loader').style.display='none';if(d.video_url){document.getElementById('status').innerText="Done! ✅";let v=document.getElementById('v');v.src=d.video_url;v.style.display='block';let dl=document.getElementById('dl');dl.href=d.video_url;dl.style.display='block';}else{document.getElementById('status').innerText="Error: "+d.error;}}
</script></body></html>
"""
@app.route('/')
def home(): return render_template_string(HTML)
@app.route('/generate', methods=['POST'])
def generate():
    try:
        prompt = request.get_json().get('prompt','')
        headers = {"Authorization": f"Bearer {REPLICATE_API_TOKEN}", "Content-Type":"application/json", "Prefer":"wait"}
        r = requests.post("https://api.replicate.com/v1/models/minimax/video-01/predictions", headers=headers, json={"input":{"prompt":prompt}})
        data = r.json(); pid = data.get('id')
        if not pid: return jsonify({"error": str(data.get('detail') or data.get('error') or data)})
        for _ in range(40):
            time.sleep(3)
            c = requests.get(f"https://api.replicate.com/v1/predictions/{pid}", headers=headers).json()
            if c.get('status')=='succeeded':
                out=c.get('output'); return jsonify({"video_url": out[0] if isinstance(out,list) else out})
            if c.get('status') in ['failed','canceled']: return jsonify({"error": "Failed: " + str(c.get('error'))})
        return jsonify({"error":"Timeout, try again"})
    except Exception as e: return jsonify({"error":str(e)})
if __name__=='__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
