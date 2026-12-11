import os, re, urllib.parse
from flask import Flask, request, render_template_string, jsonify
import requests, time
from datetime import datetime
import pytz

app = Flask(__name__)
REPLICATE_API_TOKEN = os.environ.get("REPLICATE_API_TOKEN", "")
STATS = {"chats": 0, "videos": 0}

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
.main{flex:1;display:flex;flex-direction:column;overflow:hidden}
.header{padding:12px 20px;border-bottom:1px solid #e5e5e5;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px}
.header b{font-size:18px}
.time-box{text-align:right;font-size:12px;line-height:1.4}
.time-box b{font-size:14px;color:#10a37f}
.header span{font-size:12px;background:#10a37f;color:white;padding:5px 10px;border-radius:20px}
.chat{flex:1;overflow-y:auto;padding:20px;max-width:800px;width:100%;margin:auto}
.msg{padding:16px 10px;display:flex;gap:15px;border-bottom:1px solid #f0f0f0}
.avatar{width:36px;height:36px;border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:18px;flex-shrink:0}
.user .avatar{background:#5436DA;color:white}
.ai .avatar{background:#10a37f;color:white}
.msg-text{flex:1;line-height:1.6;font-size:15px;white-space:pre-wrap;word-break:break-word}
.msg-text video{width:100%;max-width:600px;border-radius:10px;margin-top:10px}
.msg-text a{display:inline-block;margin-top:10px;background:#10a37f;color:white;padding:10px 18px;border-radius:8px;text-decoration:none;font-weight:bold}
.welcome{text-align:center;padding:30px 20px}
.welcome h1{font-size:32px;margin-bottom:5px}
.welcome p{color:#6e6e80}
.dashboard{display:none;padding:20px;max-width:800px;width:100%;margin:auto;overflow-y:auto}
.dashboard.show{display:block}
.cards{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:15px 0}
.card{background:#f7f7f8;border-radius:12px;padding:18px;text-align:center}
.card b{font-size:28px;display:block;color:#10a37f}
.card span{font-size:13px;color:#666}
.card.white{background:#fff;border:1px solid #eee}
.info-box{background:#f7f7f8;border-radius:12px;padding:16px;margin-top:12px;font-size:14px;line-height:1.8}
.mode{display:flex;gap:8px;justify-content:center;margin:10px}
.mode button{padding:10px 18px;border-radius:20px;border:1px solid #ddd;background:#fff;cursor:pointer;font-weight:bold}
.mode button.active{background:#10a37f;color:white;border-color:#10a37f}
.input-area{padding:15px;max-width:800px;width:100%;margin:auto}
.input-box{display:flex;gap:10px;border:1px solid #d9d9e3;border-radius:12px;padding:8px;box-shadow:0 2px 10px rgba(0,0,0,0.08)}
.input-box textarea{flex:1;border:none;outline:none;resize:none;font-size:16px;padding:8px;font-family:Arial}
.input-box button{background:#10a37f;color:white;border:none;padding:10px 16px;border-radius:8px;font-size:16px;cursor:pointer}
.loader{width:25px;height:25px;border:3px solid #eee;border-top:3px solid #10a37f;border-radius:50%;animation:spin 1s linear infinite;margin:10px 0}
@keyframes spin{to{transform:rotate(360deg)}}
@media(max-width:768px){.cards{grid-template-columns:1fr 1fr}}
</style></head>
<body>
<div class="sidebar">
<button class="newchat" onclick="showChat()">+ New chat</button>
<div class="side-item" id="navDash" onclick="showDashboard()">📊 Dashboard</div>
<div class="side-item active" id="navChat" onclick="showChat()">💬 Chat</div>
<div class="side-item" onclick="showChat();setMode('video',this)">🎬 Video</div>
<div class="side-foot">CELESTINE SHOP<br>celestinebugi@gmail.com<br>07011175105, 09113203752<br><br><span id="sideTime">Loading time...</span></div>
</div>
<div class="main">
<div class="header"><div><b>Celestine AI</b> <span>● Online</span></div><div class="time-box"><b id="clock">--:--:--</b><br><span id="dateLine">Loading date...</span><br><span>Lagos, Nigeria 🇳🇬</span></div></div>

<div class="dashboard" id="dashboard">
<h2>📊 Dashboard</h2><p style="color:#666">Welcome back! Here's your Celestine AI activity.</p>
<div class="cards">
<div class="card"><b id="statChats">0</b><span>💬 Total Chats</span></div>
<div class="card"><b id="statVideos">0</b><span>🎬 Videos Made</span></div>
<div class="card"><b id="dashClock">--:--</b><span>⏰ Current Time</span></div>
<div class="card"><b id="dashDate">--</b><span>📅 Today's Date</span></div>
</div>
<div class="info-box">
<b>🕒 Time & Date Info</b><br>
📅 Date: <span id="infoDate">--</span><br>
⏰ Time: <span id="infoTime">--</span><br>
📍 Location: Lagos, Nigeria (GMT+1)<br>
🤖 AI Status: <span style="color:#10a37f;font-weight:bold">● Online</span><br>
💬 Chat: FREE Forever<br>
🎬 Video: Needs Replicate Credit
</div>
<div class="info-box">
<b>⚡ Quick Actions</b><br>
<button onclick="showChat();setMode('chat',null)" style="padding:10px 16px;border:none;background:#10a37f;color:white;border-radius:8px;cursor:pointer;margin:5px">💬 Start Chatting</button>
<button onclick="showChat();setMode('video',null)" style="padding:10px 16px;border:none;background:#5436DA;color:white;border-radius:8px;cursor:pointer;margin:5px">🎬 Make Video</button>
<button onclick="askTime()" style="padding:10px 16px;border:none;background:#eee;border-radius:8px;cursor:pointer;margin:5px">⏰ What time is it?</button>
</div>
</div>

<div class="chat" id="chat"><div class="welcome" id="welcome"><h1>✨ Celestine AI</h1><p>How can I help you today?</p><p style="font-size:13px">🕒 <span id="welcomeTime">--</span> • 📅 <span id="welcomeDate">--</span> • Lagos, Nigeria</p></div></div>
<div class="input-area" id="inputArea">
<div class="mode"><button id="btnChat" class="active" onclick="setMode('chat',null)">💬 Chat</button><button id="btnVideo" onclick="setMode('video',null)">🎬 Video</button></div>
<div class="input-box"><textarea id="prompt" rows="1" placeholder="Message Celestine AI..."></textarea><button onclick="send()">➤</button></div>
<p style="text-align:center;color:#999;font-size:11px">Celestine AI • <span id="footerTime">--</span></p>
</div></div>
<script>
let mode='chat';
let chatCount=parseInt(localStorage.getItem('cel_chats')||'0');
let videoCount=parseInt(localStorage.getItem('cel_videos')||'0');
function updateStats(){document.getElementById('statChats').innerText=chatCount;document.getElementById('statVideos').innerText=videoCount;}
updateStats();
function updateClock(){
 let now=new Date();
 let timeStr=now.toLocaleTimeString('en-NG',{timeZone:'Africa/Lagos',hour:'2-digit',minute:'2-digit',second:'2-digit'});
 let dateStr=now.toLocaleDateString('en-NG',{timeZone:'Africa/Lagos',weekday:'long',year:'numeric',month:'long',day:'numeric'});
 document.getElementById('clock').innerText=timeStr;
 document.getElementById('dateLine').innerText=dateStr;
 document.getElementById('sideTime').innerText=dateStr+' | '+timeStr;
 document.getElementById('dashClock').innerText=timeStr;
 document.getElementById('dashDate').innerText=dateStr;
 document.getElementById('infoDate').innerText=dateStr;
 document.getElementById('infoTime').innerText=timeStr;
 document.getElementById('welcomeTime').innerText=timeStr;
 document.getElementById('welcomeDate').innerText=dateStr;
 document.getElementById('footerTime').innerText=dateStr+' | '+timeStr;
}
setInterval(updateClock,1000);updateClock();
function showDashboard(){document.getElementById('dashboard').classList.add('show');document.getElementById('chat').style.display='none';document.getElementById('inputArea').style.display='none';document.querySelectorAll('.side-item').forEach(x=>x.classList.remove('active'));document.getElementById('navDash').classList.add('active');fetch('/stats').then(r=>r.json()).then(d=>{if(d.chats!==undefined){document.getElementById('statChats').innerText=d.chats;document.getElementById('statVideos').innerText=d.videos;}});}
function showChat(){document.getElementById('dashboard').classList.remove('show');document.getElementById('chat').style.display='block';document.getElementById('inputArea').style.display='block';document.querySelectorAll('.side-item').forEach(x=>x.classList.remove('active'));document.getElementById('navChat').classList.add('active');}
function askTime(){showChat();document.getElementById('prompt').value='What time is it?';send();}
function setMode(m,el){mode=m;document.getElementById('btnChat').className=m=='chat'?'active':'';document.getElementById('btnVideo').className=m=='video'?'active':'';document.getElementById('prompt').placeholder=m=='chat'?'Message Celestine AI... Ask anything':'Describe your video...';if(el){document.querySelectorAll('.side-item').forEach(x=>x.classList.remove('active'));el.classList.add('active');}}
async function send(){let p=document.getElementById('prompt').value.trim();if(!p)return;document.getElementById('welcome').style.display='none';let chat=document.getElementById('chat');chat.innerHTML+='<div class="msg user"><div class="avatar">👤</div><div class="msg-text">'+p.replace(/</g,'&lt;')+'</div></div>';let id='ai'+Date.now();chat.innerHTML+='<div class="msg ai" id="'+id+'"><div class="avatar">✨</div><div class="msg-text">'+(mode=='chat'?'Thinking...':'Generating video...')+'<br><div class="loader"></div></div></div>';document.getElementById('prompt').value='';chat.scrollTop=chat.scrollHeight;let url=mode=='chat'?'/chat':'/generate';let r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt:p})});let d=await r.json();let el=document.getElementById(id).querySelector('.msg-text');if(mode=='chat'){el.innerText=d.reply||'Error, try again';chatCount++;localStorage.setItem('cel_chats',chatCount);updateStats();}else{if(d.video_url){el.innerHTML='Here is your video! ✅<br><video controls src="'+d.video_url+'"></video><br><a href="'+d.video_url+'" download>⬇️ Download Video</a>';videoCount++;localStorage.setItem('cel_videos',videoCount);updateStats();}else{el.innerText='Video needs Replicate credit. Chat is FREE!';}}chat.scrollTop=chat.scrollHeight;}
document.getElementById('prompt').addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();send();}});
</script></body></html>
"""
@app.route('/')
def home(): return render_template_string(HTML)

@app.route('/stats')
def stats(): return jsonify(STATS)

@app.route('/chat', methods=['POST'])
def chat():
    try:
        STATS["chats"]+=1
        prompt = request.get_json().get('prompt','').strip()
        low = prompt.lower()
        # TIME & DATE - LIVE
        try:
            lagos = pytz.timezone("Africa/Lagos")
            now = datetime.now(lagos)
            time_str = now.strftime("%I:%M:%S %p")
            date_str = now.strftime("%A, %d %B %Y")
            full = f"{date_str} | {time_str} (Lagos, Nigeria)"
        except:
            now = datetime.now()
            time_str = now.strftime("%I:%M:%S %p")
            date_str = now.strftime("%A, %d %B %Y")
            full = f"{date_str} | {time_str}"
        if any(x in low for x in ["what time","time is it","current time","what's the time","time now"]):
            return jsonify({"reply": f"⏰ Current Time: {time_str}\n📅 Today's Date: {date_str}\n📍 Location: Lagos, Nigeria (GMT+1)\n\nIs there anything else you need?"})
        if any(x in low for x in ["what date","today's date","what day","date today","what is today"]):
            return jsonify({"reply": f"📅 Today is {date_str}\n⏰ Time now is {time_str} (Lagos Time)\n\nHow can I help you today?"})
        if "dashboard" in low:
            return jsonify({"reply": f"📊 DASHBOARD:\n\n💬 Total Chats: {STATS['chats']}\n🎬 Videos Made: {STATS['videos']}\n⏰ Time: {time_str}\n📅 Date: {date_str}\n📍 Lagos, Nigeria\n🤖 Status: Online\n\nClick Dashboard on the left to see it!"})
        if low in ["hi","hello","hey","yo"]:
            return jsonify({"reply": f"Hi! 😊 How are you? I'm Celestine AI!\n\n⏰ Time: {time_str}\n📅 Date: {date_str}\n\nWhat can I help you with today?"})
        if "how are you" in low:
            return jsonify({"reply": "I'm doing very well, thank you! 😊 How about you? What do you want us to talk about today?"})
        if "who are you" in low or "your name" in low:
            return jsonify({"reply": "I'm Celestine AI! ✨ A smart AI made in Lagos, Nigeria. I can chat, answer questions, help with homework, write stories, give business ideas, and make videos. Ask me anything!"})
        if low in ["bye","goodbye"]:
            return jsonify({"reply": "Bye bye! 👋 Take care, I will be here when you come back. God bless you! ❤️"})
        if "thank" in low:
            return jsonify({"reply": "You're welcome! 😊 Anytime! What else do you want to ask?"})
        try:
            m = re.findall(r"(\d+\s*[\+\-\*\/x]\s*\d+)", prompt.replace("x","*").replace("X","*"))
            if m and any(c in prompt for c in ["+","-","*","/","x","X"]):
                res = eval(m[0])
                return jsonify({"reply": f"The answer is: {m[0]} = {res} ✅\n\nWant me to explain step by step?"})
        except: pass
        try:
            url = "https://text.pollinations.ai/" + urllib.parse.quote(prompt) + "?model=openai&system=" + urllib.parse.quote("You are Celestine AI, a very smart friendly AI from Lagos. Answer any question fully, clearly, in simple English. Give real answers.")
            r = requests.get(url, timeout=25, headers={"User-Agent":"Mozilla/5.0"})
            if r.status_code == 200 and len(r.text.strip()) > 20:
                txt = r.text.strip()
                if "tell me more" not in txt.lower():
                    return jsonify({"reply": txt})
        except: pass
        try:
            topic = prompt
            for w in ["who is","what is","what are","tell me about","explain","define","who was","what was","meaning of"]:
                if topic.lower().startswith(w):
                    topic = topic[len(w):].strip()
            topic = topic.replace("?","").strip()
            s = requests.get("https://en.wikipedia.org/w/api.php", params={"action":"query","list":"search","srsearch":topic,"format":"json","srlimit":1}, timeout=15, headers={"User-Agent":"CelestineAI/1.0"}).json()
            if s.get("query",{}).get("search"):
                title = s["query"]["search"][0]["title"]
                summ = requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(title)}", timeout=15, headers={"User-Agent":"CelestineAI/1.0"}).json()
                extract = summ.get("extract","")
                if extract:
                    return jsonify({"reply": f"Here's what I know about {title}:\n\n{extract}\n\nWant me to explain more?"})
        except: pass
        try:
            d = requests.get("https://api.duckduckgo.com/", params={"q":prompt,"format":"json","no_html":1,"skip_disambig":1}, timeout=15).json()
            if d.get("AbstractText"):
                return jsonify({"reply": d["AbstractText"]})
        except: pass
        if "story" in low:
            return jsonify({"reply": "Here's a story:\n\nOnce in Lagos, there was a boy named Tobi who had no money but had a big dream. People laughed at him, but he kept working. He learned a skill on his phone. One day, a big company saw his work and gave him a job!\n\nMoral: Never give up!\n\nWant another story?"})
        if "joke" in low:
            return jsonify({"reply": "Why did the chicken cross the road in Lagos? 😂 To escape Lagos traffic!"})
        if "business" in low or "money" in low:
            return jsonify({"reply": "Top 5 business ideas in Nigeria:\n\n1. Food business\n2. POS / Mobile Money\n3. Thrift clothes (Okrika)\n4. Phone accessories\n5. Data / Airtime selling\n\nTell me how much money you have and I will give you full plan!"})
        if "god" in low:
            return jsonify({"reply": "God is believed by many people to be the Supreme Creator of the whole world - heaven and earth. Christians believe God created everything and loves us. Muslims call God Allah."})
        if "nigeria" in low:
            return jsonify({"reply": "Nigeria is the most populous country in Africa, with over 220 million people! Capital is Abuja, but Lagos is the biggest city. Nigeria is famous for Afrobeats, Nollywood, Jollof rice, and Super Eagles! 🇳🇬"})
        return jsonify({"reply": f"Okay, let's talk about: {prompt}\n\nThis is an important topic. To learn more, read about it and keep asking questions!\n\nTell me - do you want: A) Simple explanation B) Example C) Story about it? Type A, B or C!"})
    except Exception as e:
        return jsonify({"reply": "Sorry, small network issue. Ask me again!"})

@app.route('/generate', methods=['POST'])
def generate():
    try:
        STATS["videos"]+=1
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
