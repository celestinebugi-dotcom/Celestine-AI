import os
from flask import Flask, request, render_template_string, jsonify
import requests, time, urllib.parse

app = Flask(__name__)
REPLICATE_API_TOKEN = os.environ.get("REPLICATE_API_TOKEN", "")

HTML = """
<!DOCTYPE html>
<html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Celestine AI</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:Arial,sans-serif;background:#fff;color:#202123;display:flex;height:100vh}
.sidebar{width:260px;background:#202123;color:white;padding:15px;display:none;flex-direction:column}
@media(min-width:768px){.sidebar{display:flex}}
.newchat{background:transparent;border:1px solid #565869;color:white;padding:12px;border-radius:8px;width:100%;text-align:left;cursor:pointer;margin-bottom:15px}
.side-item{padding:10px;border-radius:8px;color:#ECECF1;font-size:14px;cursor:pointer}
.side-item:hover,.side-item.active{background:#343541}
.side-foot{margin-top:auto;font-size:12px;color:#8e8ea0;border-top:1px solid #444;padding-top:10px}
.main{flex:1;display:flex;flex-direction:column}
.header{padding:12px 20px;border-bottom:1px solid #e5e5e5;display:flex;align-items:center;justify-content:space-between}
.header b{font-size:18px}
.header span{font-size:12px;background:#10a37f;color:white;padding:5px 10px;border-radius:20px}
.chat{flex:1;overflow-y:auto;padding:20px;max-width:800px;width:100%;margin:auto}
.msg{padding:16px 10px;display:flex;gap:15px;border-bottom:1px solid #f0f0f0}
.avatar{width:36px;height:36px;border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:18px;flex-shrink:0}
.user .avatar{background:#5436DA;color:white}
.ai .avatar{background:#10a37f;color:white}
.msg-text{flex:1;line-height:1.6;font-size:15px;white-space:pre-wrap;word-break:break-word}
.msg-text video{width:100%;max-width:600px;border-radius:10px;margin-top:10px}
.msg-text a{display:inline-block;margin-top:10px;background:#10a37f;color:white;padding:10px 18px;border-radius:8px;text-decoration:none;font-weight:bold}
.welcome{text-align:center;padding:60px 20px}
.welcome h1{font-size:32px}
.welcome p{color:#6e6e80}
.mode{display:flex;gap:8px;justify-content:center;margin:10px}
.mode button{padding:10px 18px;border-radius:20px;border:1px solid #ddd;background:#fff;cursor:pointer;font-weight:bold}
.mode button.active{background:#10a37f;color:white;border-color:#10a37f}
.input-area{padding:15px;max-width:800px;width:100%;margin:auto}
.input-box{display:flex;gap:10px;border:1px solid #d9d9e3;border-radius:12px;padding:8px;box-shadow:0 2px 10px rgba(0,0,0,0.08)}
.input-box textarea{flex:1;border:none;outline:none;resize:none;font-size:16px;padding:8px;font-family:Arial}
.input-box button{background:#10a37f;color:white;border:none;padding:10px 16px;border-radius:8px;font-size:16px;cursor:pointer}
.loader{width:25px;height:25px;border:3px solid #eee;border-top:3px solid #10a37f;border-radius:50%;animation:spin 1s linear infinite;margin:10px 0}
@keyframes spin{to{transform:rotate(360deg)}}
</style></head>
<body>
<div class="sidebar">
<button class="newchat" onclick="location.reload()">+ New chat</button>
<div class="side-item active" onclick="setMode('chat',this)">💬 Chat</div>
<div class="side-item" onclick="setMode('video',this)">🎬 Video</div>
<div class="side-foot">CELESTINE SHOP<br>celestinebugi@gmail.com<br>07011175105, 09113203752</div>
</div>
<div class="main">
<div class="header"><b>Celestine AI</b><span>● Online</span></div>
<div class="chat" id="chat">
<div class="welcome" id="welcome">
<h1>✨ Celestine AI</h1><p>How can I help you today?</p>
</div>
</div>
<div class="input-area">
<div class="mode">
<button id="btnChat" class="active" onclick="setMode('chat',null)">💬 Chat</button>
<button id="btnVideo" onclick="setMode('video',null)">🎬 Video</button>
</div>
<div class="input-box">
<textarea id="prompt" rows="1" placeholder="Message Celestine AI..."></textarea>
<button onclick="send()">➤</button>
</div>
<p style="text-align:center;color:#999;font-size:11px">Celestine AI can make mistakes. Check important info.</p>
</div>
</div>
<script>
let mode='chat';
function setMode(m,el){
 mode=m;
 document.getElementById('btnChat').className=m=='chat'?'active':'';
 document.getElementById('btnVideo').className=m=='video'?'active':'';
 document.getElementById('prompt').placeholder=m=='chat'?'Message Celestine AI... Ask anything':'Describe your video...';
 if(el){document.querySelectorAll('.side-item').forEach(x=>x.classList.remove('active'));el.classList.add('active');}
}
async function send(){
 let p=document.getElementById('prompt').value.trim(); if(!p) return;
 document.getElementById('welcome').style.display='none';
 let chat=document.getElementById('chat');
 chat.innerHTML+='<div class="msg user"><div class="avatar">👤</div><div class="msg-text">'+p.replace(/</g,'&lt;')+'</div></div>';
 let id='ai'+Date.now();
 chat.innerHTML+='<div class="msg ai" id="'+id+'"><div class="avatar">✨</div><div class="msg-text">'+(mode=='chat'?'Thinking...':'Generating video...')+'<br><div class="loader"></div></div></div>';
 document.getElementById('prompt').value=''; chat.scrollTop=chat.scrollHeight;
 let url=mode=='chat'?'/chat':'/generate';
 let r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt:p})});
 let d=await r.json();
 let el=document.getElementById(id).querySelector('.msg-text');
 if(mode=='chat'){ el.innerText=d.reply||('Error: '+(d.error||'Try again')); }
 else{
   if(d.video_url){el.innerHTML='Here is your video! ✅<br><video controls src="'+d.video_url+'"></video><br><a href="'+d.video_url+'" download>⬇️ Download Video</a>';}
   else{el.innerText='Video needs Replicate credit. Chat is still FREE!';}
 }
 chat.scrollTop=chat.scrollHeight;
}
document.getElementById('prompt').addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();send();}});
</script></body></html>
"""
@app.route('/')
def home(): return render_template_string(HTML)

@app.route('/chat', methods=['POST'])
def chat():
    try:
        prompt = request.get_json().get('prompt','')
        url = "https://text.pollinations.ai/" + urllib.parse.quote(f"You are Celestine AI, a friendly helpful AI from Lagos, Nigeria. Answer clearly, helpfully, in simple English. User: {prompt}")
        r = requests.get(url, timeout=30)
        if r.status_code==200 and r.text.strip():
            return jsonify({"reply": r.text.strip()})
        return jsonify({"reply": "I am Celestine AI! You asked: "+prompt+". Ask me anything!"})
    except Exception as e: return jsonify({"reply": f"I am Celestine AI! You said: {prompt}. Ask me anything!"})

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
            if c.get('status') in ['failed','canceled']: return jsonify({"error": "Failed"})
        return jsonify({"error":"Timeout"})
    except Exception as e: return jsonify({"error":str(e)})

if __name__=='__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
