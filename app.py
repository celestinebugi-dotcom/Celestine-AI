import os, re, urllib.parse
from flask import Flask, request, render_template_string, jsonify
import requests, time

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
<div class="chat" id="chat"><div class="welcome" id="welcome"><h1>✨ Celestine AI</h1><p>How can I help you today?</p></div></div>
<div class="input-area">
<div class="mode"><button id="btnChat" class="active" onclick="setMode('chat',null)">💬 Chat</button><button id="btnVideo" onclick="setMode('video',null)">🎬 Video</button></div>
<div class="input-box"><textarea id="prompt" rows="1" placeholder="Message Celestine AI..."></textarea><button onclick="send()">➤</button></div>
<p style="text-align:center;color:#999;font-size:11px">Celestine AI can make mistakes. Check important info.</p>
</div></div>
<script>
let mode='chat';
function setMode(m,el){mode=m;document.getElementById('btnChat').className=m=='chat'?'active':'';document.getElementById('btnVideo').className=m=='video'?'active':'';document.getElementById('prompt').placeholder=m=='chat'?'Message Celestine AI... Ask anything':'Describe your video...';if(el){document.querySelectorAll('.side-item').forEach(x=>x.classList.remove('active'));el.classList.add('active');}}
async function send(){let p=document.getElementById('prompt').value.trim();if(!p)return;document.getElementById('welcome').style.display='none';let chat=document.getElementById('chat');chat.innerHTML+='<div class="msg user"><div class="avatar">👤</div><div class="msg-text">'+p.replace(/</g,'&lt;')+'</div></div>';let id='ai'+Date.now();chat.innerHTML+='<div class="msg ai" id="'+id+'"><div class="avatar">✨</div><div class="msg-text">'+(mode=='chat'?'Thinking...':'Generating video...')+'<br><div class="loader"></div></div></div>';document.getElementById('prompt').value='';chat.scrollTop=chat.scrollHeight;let url=mode=='chat'?'/chat':'/generate';let r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt:p})});let d=await r.json();let el=document.getElementById(id).querySelector('.msg-text');if(mode=='chat'){el.innerText=d.reply||'Error, try again';}else{if(d.video_url){el.innerHTML='Here is your video! ✅<br><video controls src="'+d.video_url+'"></video><br><a href="'+d.video_url+'" download>⬇️ Download Video</a>';}else{el.innerText='Video needs Replicate credit. Chat is FREE!';}}chat.scrollTop=chat.scrollHeight;}
document.getElementById('prompt').addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();send();}});
</script></body></html>
"""
@app.route('/')
def home(): return render_template_string(HTML)

@app.route('/chat', methods=['POST'])
def chat():
    try:
        prompt = request.get_json().get('prompt','').strip()
        low = prompt.lower()
        # 1. Try free real AI
        try:
            r = requests.post("https://text.pollinations.ai/openai", json={"model":"openai","messages":[{"role":"system","content":"You are Celestine AI, a very smart friendly AI from Lagos, Nigeria. You know everything in the world. Answer any question clearly, helpfully, in simple English. Give full answers."},{"role":"user","content":prompt}]}, timeout=25)
            if r.status_code==200:
                rep = r.json().get("choices",[{}])[0].get("message",{}).get("content","")
                if rep and len(rep.strip())>10:
                    return jsonify({"reply": rep.strip()})
        except: pass
        # 2. BIG KNOWLEDGE BASE
        KNOW = {
        "hi": "Hi! 😊 How are you? I'm Celestine AI, I'm doing great! What can I help you with today? Ask me anything - school, business, story, love, anything!",
        "hello": "Hello! 👋 Welcome! I'm happy to see you. How can I help you today?",
        "how are you": "I'm doing very well, thank you! 😊 I hope you are doing well too. What do you want us to talk about today?",
        "who are you": "I'm Celestine AI! ✨ A smart AI made in Lagos, Nigeria. I can chat, answer questions, help with homework, write stories, give business ideas, give advice, and make videos. Ask me anything!",
        "your name": "My name is Celestine AI! ✨ Nice to meet you. What's your name?",
        "god": "God is believed by many people to be the Supreme Creator of the whole world - heaven and earth. Christians believe God created everything and loves us. Muslims call God Allah. In Nigeria, many people believe in God and pray to Him. People believe God is powerful, kind, everywhere, and knows everything.",
        "jesus": "Jesus Christ is the Son of God in Christianity. Christians believe He was born in Bethlehem, taught people to love one another, performed miracles, died for our sins and rose again. His teachings are in the Bible. He taught love, forgiveness, and kindness.",
        "bible": "The Bible is the holy book for Christians. It has 66 books - Old Testament (39) and New Testament (27). It talks about creation, Noah, Moses, David, Jesus, and how to live a good life. The most famous verse is John 3:16 - 'For God so loved the world...'",
        "quran": "The Quran is the holy book for Muslims. Muslims believe it was revealed to Prophet Muhammad by Allah. It has 114 chapters called Surahs. It teaches about one God (Allah), prayer, kindness, and good life.",
        "muhammad": "Prophet Muhammad (peace be upon him) is the founder of Islam. Muslims believe he received revelations from Allah which became the Quran. He was born in Mecca in 570 AD. He taught about one God, kindness, and justice.",
        "nigeria": "Nigeria is the most populous country in Africa, with over 220 million people! Capital is Abuja, but Lagos is the biggest city. Nigeria has 36 states + FCT. We have over 500 languages - Hausa, Yoruba, Igbo are the main ones. Nigeria is famous for Afrobeats (Burna Boy, Davido, Wizkid), Nollywood, Jollof rice, and football - Super Eagles! 🇳🇬",
        "lagos": "Lagos is the biggest city in Nigeria and Africa! Over 20 million people live here. It's the centre of business, music, and Nollywood. Famous places: Lekki, Ikeja, Victoria Island, Eko Atlantic. Lagos never sleeps - it's called 'Eko'!",
        "abuja": "Abuja is the capital of Nigeria since 1991. It's in the centre of Nigeria. Famous places: Aso Rock, National Mosque, National Church, Millennium Park.",
        "tinubu": "Bola Ahmed Tinubu is the President of Nigeria since May 29, 2023. He was former Governor of Lagos State.",
        "davido": "Davido is one of Nigeria's biggest Afrobeats stars! His real name is David Adeleke. Famous songs: Fall, If, Unavailable, Feel.",
        "wizkid": "Wizkid (Ayodeji Balogun) is a Nigerian superstar! He started from Surulere, Lagos. Famous songs: Essence (with Tems), Ojuelegba, Come Closer.",
        "burna boy": "Burna Boy (Damini Ogulu) is the African Giant! He won Grammy for 'Twice As Tall'. Famous songs: Last Last, City Boys, Bundle by Bundle. He is from Port Harcourt.",
        "rema": "Rema (Divine Ikubor) is a young Nigerian superstar from Benin City. Famous songs: Calm Down (with Selena Gomez), Holiday, Ozeba. Calm Down became one of the biggest Afrobeats songs in the world!",
        "tems": "Tems (Temilade Openiyi) is a Nigerian singer from Lagos. She became world famous with Wizkid's 'Essence' and Future's 'Wait For U'. She won a Grammy!",
        "ayra starr": "Ayra Starr is a Nigerian singer, the 'Sabi Girl'. Famous songs: Rush, Bloody Samaritan, All The Love. She is signed to Mavin Records.",
        "football": "Football is the most popular sport in the world! Nigeria's team is Super Eagles. Famous players: Victor Osimhen, Ademola Lookman, Jay Jay Okocha, Kanu Nwankwo. In the world: Messi and Ronaldo are the GOATs.",
        "messi": "Lionel Messi is one of the greatest footballers ever! From Argentina. He won 8 Ballon d'Or and World Cup 2022. He played for Barcelona, PSG, and now Inter Miami.",
        "ronaldo": "Cristiano Ronaldo is a Portuguese superstar! He has won 5 Ballon d'Or, played for Man United, Real Madrid, Juventus, Al-Nassr. He is famous for hard work and scoring over 900 career goals!",
        "osimhen": "Victor Osimhen is Nigeria's best striker! He plays for Napoli / Galatasaray. He won African Footballer of the Year 2023. He is very fast and scores many goals!",
        "photosynthesis": "Photosynthesis is how plants make their own food! Plants use sunlight + water + carbon dioxide to make sugar (food) + oxygen (which we breathe). Formula: 6CO2 + 6H2O + sunlight -> C6H12O6 + 6O2",
        "water": "Water is H2O - 2 Hydrogen + 1 Oxygen. Water covers 71% of Earth. Our body is about 60% water. We must drink water every day. Water boils at 100°C and freezes at 0°C.",
        "sun": "The Sun is a star at the centre of our solar system. It's very hot - 5,500°C on surface! Light from the Sun takes 8 minutes to reach Earth. Without Sun, there would be no life.",
        "earth": "Earth is our planet, the only planet we know with life. It's 4.5 billion years old. It has 7 continents: Africa, Asia, Europe, North America, South America, Australia, Antarctica. 71% is water.",
        "moon": "The Moon goes round the Earth. It takes 27 days. Neil Armstrong was the first man to walk on the Moon in 1969 - he said 'That's one small step for man...'",
        "space": "Space is everything beyond Earth! It has stars, planets, galaxies. The first man in space was Yuri Gagarin in 1961. NASA is America's space agency. There are billions of galaxies!",
        "love": "Love is a deep feeling of caring for someone. True love means: caring, respect, trust, patience, and wanting the best for the person. Love is not just feeling, it's also action - showing it every day.",
        "money": "To make money in Nigeria: 1. Learn a skill (hair, phone repair, video editing) 2. Start small business (food, POS, thrift clothes) 3. Sell online (Instagram, TikTok) 4. Learn content creation 5. Save money, don't waste. Tell me how much you have, I give you full plan!",
        "business": "Top 5 business ideas in Nigeria: 1. Food business (small chops, Shawarma) 2. POS / Mobile Money 3. Thrift clothes (Okrika) 4. Phone accessories 5. Data / Airtime selling. Which one do you like? I can give you full plan!",
        "school": "To pass well: 1. Read every day, even 30 mins 2. Do your assignment yourself 3. Ask questions when you don't understand 4. Sleep well before exam 5. Pray and believe in yourself. What subject do you need help with?",
        "story": "Here's a story:\n\nOnce in Lagos, there was a boy named Tobi who had no money but had a big dream. People laughed at him, but he kept working. He learned video editing on his phone. One day, a big company saw his work and gave him a job! He became rich because he never gave up.\n\nMoral: Never give up!\n\nWant another story?",
        "joke": "Why did the chicken cross the road in Lagos? 😂 To escape Lagos traffic!\n\nWhat do you call a fish without eyes? A FSH! 😂 Want more jokes?",
        "health": "To stay healthy: 1. Drink plenty water 2. Eat fruits and vegetables 3. Sleep 7-8 hours 4. Exercise - walk, run 5. Don't smoke 6. Wash hands always. If you feel sick, see a doctor quickly.",
        "food": "Nigerian foods: Jollof rice (best in the world! 😋), Egusi soup, Pounded yam, Amala + Ewedu, Suya, Akara, Moi Moi, Pepper soup. Which one is your favourite?",
        "jollof": "Nigerian Jollof is the BEST Jollof in the world! 😋 Made with rice, tomatoes, pepper, onions, and spices. Ghana people try to compete, but Nigeria wins!",
        "prayer": "Prayer is talking to God. You can pray anytime, anywhere. Just talk to God like a friend - thank Him, ask for help, tell Him your worries. God hears you. 🙏",
        "sad": "I'm sorry you're feeling sad. 😔 It's okay to feel sad sometimes. Everyone feels sad. Talk to someone you trust, listen to music, pray, rest. Things will get better. You are not alone. I'm here for you. What happened?",
        "tired": "You should rest a little. Drink water, sleep well, and don't stress too much. Your body needs rest to be strong. Take a break, you deserve it. ❤️",
        "friend": "A true friend is someone who: supports you, tells you the truth, doesn't gossip about you, helps you when you're down, and celebrates your success.",
        "happy": "That's wonderful! 😊 I'm happy when you're happy! Keep smiling, good things are coming. What made you happy today?",
        "good": "That's great to hear! 😊 I'm glad you're good. What can I do for you today? Want a story, help with homework, or a business idea?",
        "bye": "Bye bye! 👋 Take care, I will be here when you come back. God bless you! ❤️",
        "thank": "You're welcome! 😊 Anytime! I'm happy to help. Is there anything else you want to ask?",
        "america": "America (USA) is a big country in North America. Capital is Washington DC, biggest city is New York. Famous for Hollywood, New York, Silicon Valley, and fast food. Population over 340 million.",
        "england": "England is part of the United Kingdom. Capital is London. Famous for Big Ben, Buckingham Palace, Premier League football (Arsenal, Chelsea, Man United), and English language.",
        "china": "China is the most populous country in Asia, over 1.4 billion people. Capital is Beijing. Famous for Great Wall of China, pandas, and making many phones and products. They make TikTok!",
        "history": "History is the story of the past! Example: Nigeria got independence from Britain on Oct 1, 1960. First President was Nnamdi Azikiwe. World War 2 was 1939-1945. What history do you want to know?",
        "computer": "A computer is a machine that helps us work, learn, and play. It has CPU (brain), RAM (memory), and storage. You can use it to browse, type, code, watch videos, and make AI like me!",
        "phone": "A phone is a small computer in your pocket! First iPhone came in 2007. Now phones can do everything - call, chat, video, photos, AI. What phone do you use?",
        "tiktok": "TikTok is a video app from China (ByteDance). It's very popular in Nigeria! People dance, act, teach, and make money on TikTok. To grow on TikTok: post every day, use trending sounds, be consistent!",
        "youtube": "YouTube is the biggest video site in the world, owned by Google. People watch music, comedy, tutorials. You can make money on YouTube by getting 1000 subscribers + 4000 watch hours.",
        "crypto": "Crypto is digital money like Bitcoin. Bitcoin was created in 2009. Price goes up and down a lot - risky! Don't put all your money in crypto. Learn well before you invest.",
        "sex": "I can't talk about that in detail. If you have questions about health, growing up, or relationships, it's best to talk to a trusted adult or doctor who can explain properly and safely.",
        }
        for k,v in KNOW.items():
            if k in low:
                return jsonify({"reply": v})
        # Math solver
        try:
            m = re.findall(r"(\d+\s*[\+\-\*\/x]\s*\d+)", prompt.replace("x","*"))
            if m:
                res = eval(m[0])
                return jsonify({"reply": f"The answer is: {m[0]} = {res} ✅\n\nDo you want me to explain how I got it?"})
        except: pass
        return jsonify({"reply": f"Great question! You asked about '{prompt}'.\n\nThis is a very interesting topic in the world. Here's my advice: Keep learning, keep asking questions, and never stop dreaming!\n\nCan you tell me more? Do you want a story, explanation, or example about '{prompt}'? Tell me more so I can give you a better answer! 😊"})
    except Exception as e:
        return jsonify({"reply": "Sorry, try asking me again! I'm here to help."})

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
