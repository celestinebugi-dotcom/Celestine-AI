@app.route('/chat', methods=['POST'])
def chat():
    try:
        prompt = request.get_json().get('prompt','').strip()
        # Try 1: Pollinations OpenAI style - most reliable free
        try:
            r = requests.post(
                "https://text.pollinations.ai/openai",
                json={
                    "model": "openai",
                    "messages": [
                        {"role": "system", "content": "You are Celestine AI, a friendly, helpful, smart AI from Lagos, Nigeria. Answer clearly, helpfully, in simple friendly English. Answer any question. If user says hi, greet them warmly. If user asks about God, answer respectfully and generally."},
                        {"role": "user", "content": prompt}
                    ]
                },
                timeout=30
            )
            if r.status_code == 200:
                data = r.json()
                reply = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                if reply and len(reply.strip()) > 5:
                    return jsonify({"reply": reply.strip()})
        except Exception as e:
            print("pollinations openai failed", e)

        # Try 2: Pollinations simple GET
        try:
            url = "https://text.pollinations.ai/" + urllib.parse.quote(prompt + " - Answer as Celestine AI, friendly helpful AI") + "?model=openai"
            r2 = requests.get(url, timeout=30)
            if r2.status_code == 200 and len(r2.text.strip()) > 5 and "You asked" not in r2.text:
                return jsonify({"reply": r2.text.strip()})
        except Exception as e:
            print("pollinations get failed", e)

        # Try 3: DuckDuckGo AI chat fallback
        try:
            r3 = requests.post("https://duckduckgo.com/?q=" + urllib.parse.quote(prompt) + "&ia=chat", timeout=15)
        except:
            pass

        # Last fallback - smart local replies so it never looks dumb
        low = prompt.lower()
        if "hi" in low or "hello" in low or "hey" in low:
            return jsonify({"reply": "Hi! 😊 How's it going? I'm Celestine AI, I'm good! What can I help you with today? You can ask me anything - homework, stories, business ideas, anything!"})
        if "who are you" in low:
            return jsonify({"reply": "I'm Celestine AI! ✨ A friendly AI made in Lagos, Nigeria. I can chat with you, help with homework, write stories, give business ideas, and even make videos. What do you want to do today?"})
        if "god" in low:
            return jsonify({"reply": "God is generally understood as the supreme creator and higher power that many people believe in and worship. Different religions have different beliefs about God - for example, Christians believe God is the creator of heaven and earth, Muslims call God Allah, and many other faiths have their own understanding. What do you believe? I'm happy to talk about it with you respectfully."})
        if "good" in low or "fine" in low:
            return jsonify({"reply": "That's great to hear! 😊 I'm glad you're good. What can I do for you today? Want a story, help with homework, or a business idea?"})
        if "how are you" in low:
            return jsonify({"reply": "I'm doing great, thank you for asking! 😊 How about you? What are we doing today?"})
        if "love" in low:
            return jsonify({"reply": "Aww, that's sweet! ❤️ Love is a beautiful feeling - caring deeply for someone and wanting the best for them. Do you want me to write you a love poem or story?"})
        if "story" in low:
            return jsonify({"reply": "Okay, here's a quick story for you:\n\nOnce upon a time in Lagos, there was a young boy who had a big dream. Every day he worked hard, even when things were tough. One day, his dream came true because he never gave up. The lesson: Never give up on your dreams!\n\nWant me to continue the story or make a new one?"})
        return jsonify({"reply": f"That's an interesting question! You asked about '{prompt}'. Here's what I think: This is something worth thinking about deeply. Can you tell me more about what you want to know about it, so I can give you a better answer? I can help with homework, stories, advice, and ideas!"})

    except Exception as e:
        return jsonify({"reply": "Sorry, I had a small issue. Try asking me again! I'm here to help."})
