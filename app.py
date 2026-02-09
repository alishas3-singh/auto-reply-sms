#!/usr/bin/env python3
"""
Auto-Reply Telegram Bot - Main Application
Uses FREE services: Telegram Bot API + Google Gemini AI
No credit card or paid services required!
"""

from flask import Flask, request, jsonify, render_template
import os
from datetime import datetime
import json
from typing import Dict, List
import threading
import time
import requests
import google.generativeai as genai
from spam_detector import SpamDetector
from contact_manager import ContactManager

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')

# Initialize Gemini AI (FREE!)
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
gemini_model = genai.GenerativeModel('gemini-pro')

# Telegram Bot Configuration (FREE!)
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_API_URL = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"

# In-memory storage (replace with database in production)
pending_messages = []
conversation_history = {}
blocked_senders = set()  # Track blocked spam senders
message_lock = threading.Lock()

# Initialize spam detector
spam_detector = SpamDetector()

# Initialize contact manager
contact_manager = ContactManager()


class MessageDraft:
    """Represents a message draft awaiting approval."""
    
    def __init__(self, chat_id: str, username: str, message_body: str, draft_reply: str, urgency: str, spam_analysis: Dict = None):
        self.id = f"{int(time.time() * 1000)}"
        self.chat_id = chat_id
        self.username = username
        self.message_body = message_body
        self.draft_reply = draft_reply
        self.urgency = urgency
        self.spam_analysis = spam_analysis or {}
        self.timestamp = datetime.now().isoformat()
        self.status = "pending"
        
    def to_dict(self):
        return {
            "id": self.id,
            "chat_id": self.chat_id,
            "username": self.username,
            "message": self.message_body,
            "draft": self.draft_reply,
            "urgency": self.urgency,
            "spam_analysis": self.spam_analysis,
            "timestamp": self.timestamp,
            "status": self.status
        }


def detect_urgency(message: str) -> str:
    """Detect urgency level of message."""
    urgent_keywords = ['urgent', 'emergency', 'asap', 'help', 'important', 'critical']
    message_lower = message.lower()
    
    urgency_score = sum(1 for keyword in urgent_keywords if keyword in message_lower)
    urgency_score += message.count('!') // 2
    
    if urgency_score >= 3:
        return "HIGH"
    elif urgency_score >= 1:
        return "MEDIUM"
    return "LOW"


def generate_draft_reply(incoming_message: str, sender: str) -> str:
    """Generate AI draft reply using Google Gemini (FREE!)."""
    
    # Get conversation history for context
    history = conversation_history.get(sender, [])
    history_text = "\n".join([
        f"{'Them' if h['direction'] == 'incoming' else 'You'}: {h['message']}" 
        for h in history[-5:]  # Last 5 messages
    ])
    
    prompt = f"""You are helping draft a text message reply.

Their message: {incoming_message}

{f"Recent conversation:\n{history_text}" if history_text else ""}

Generate a brief, natural, friendly reply (1-2 sentences). Be conversational and match their tone. Don't use greetings unless they're greeting you. Just provide the reply text, nothing else."""
    
    try:
        response = gemini_model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"⚠️ Error generating draft: {e}")
        return "Thanks for your message! I'll get back to you soon."


def send_telegram_message(chat_id: str, message: str):
    """Send message via Telegram Bot API (FREE!)."""
    try:
        url = f"{TELEGRAM_API_URL}/sendMessage"
        data = {
            "chat_id": chat_id,
            "text": message
        }
        response = requests.post(url, json=data)
        
        if response.status_code == 200:
            print(f"✅ Sent Telegram message to {chat_id}")
            return True
        else:
            print(f"❌ Error sending message: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def add_to_history(sender: str, message: str, direction: str):
    """Add message to conversation history."""
    if sender not in conversation_history:
        conversation_history[sender] = []
    
    conversation_history[sender].append({
        "message": message,
        "direction": direction,
        "timestamp": datetime.now().isoformat()
    })
    
    # Keep only last 20 messages per conversation
    if len(conversation_history[sender]) > 20:
        conversation_history[sender] = conversation_history[sender][-20:]


# ============= ROUTES =============

@app.route('/')
def index():
    """Show approval dashboard."""
    return render_template('dashboard.html')


@app.route('/api/pending', methods=['GET'])
def get_pending_messages():
    """Get all pending message drafts."""
    with message_lock:
        pending = [msg.to_dict() for msg in pending_messages if msg.status == "pending"]
    return jsonify({"messages": pending})


@app.route('/api/approve/<message_id>', methods=['POST'])
def approve_message(message_id):
    """Approve and send a message draft."""
    data = request.json
    edited_message = data.get('message')
    
    with message_lock:
        message_draft = next((msg for msg in pending_messages if msg.id == message_id), None)
        
        if not message_draft:
            return jsonify({"error": "Message not found"}), 404
        
        # Use edited message if provided, otherwise use draft
        final_message = edited_message if edited_message else message_draft.draft_reply
        
        # Send via Telegram
        success = send_telegram_message(message_draft.chat_id, final_message)
        
        if success:
            message_draft.status = "sent"
            add_to_history(message_draft.chat_id, final_message, "outgoing")
            return jsonify({"success": True, "message": "Message sent"})
        else:
            return jsonify({"error": "Failed to send message"}), 500


@app.route('/api/reject/<message_id>', methods=['POST'])
def reject_message(message_id):
    """Reject a message draft."""
    with message_lock:
        message_draft = next((msg for msg in pending_messages if msg.id == message_id), None)
        
        if not message_draft:
            return jsonify({"error": "Message not found"}), 404
        
        message_draft.status = "rejected"
        return jsonify({"success": True, "message": "Message rejected"})


@app.route('/telegram/webhook', methods=['POST'])
def telegram_webhook():
    """Handle incoming messages from Telegram webhook with spam detection."""
    try:
        data = request.json
        
        # Parse Telegram update
        if 'message' not in data:
            return jsonify({"ok": True})
        
        message = data['message']
        chat_id = str(message['chat']['id'])
        username = message['chat'].get('username', message['chat'].get('first_name', 'Unknown'))
        text = message.get('text', '')
        
        if not text:
            return jsonify({"ok": True})
        
        print(f"\n💬 Telegram message from @{username}: {text}")
        
        # 1. CHECK IF SENDER IS BLOCKED
        if spam_detector.is_blocked(chat_id):
            print(f"🚫 Blocked sender: @{username} (chat_id: {chat_id})")
            return jsonify({"ok": True, "blocked": True})
        
        # 2. SPAM DETECTION
        spam_analysis = spam_detector.analyze(text, chat_id)
        print(f"🔍 Spam Analysis: {spam_analysis['classification']} (score: {spam_analysis['spam_score']})")
        
        # 3. AUTO-REJECT HIGH-CONFIDENCE SPAM
        if spam_detector.should_auto_reject(spam_analysis):
            print(f"🗑️  Auto-rejected spam from @{username}")
            # Optionally send auto-response
            send_telegram_message(chat_id, "⚠️ Your message was flagged as spam and has been rejected.")
            return jsonify({"ok": True, "auto_rejected": True})
        
        # 4. ADD TO CONVERSATION HISTORY
        add_to_history(chat_id, text, "incoming")
        
        # 5. DETECT URGENCY
        urgency = detect_urgency(text)
        
        # 6. GENERATE DRAFT REPLY (with error handling)
        try:
            draft_reply = generate_draft_reply(text, chat_id)
        except Exception as e:
            print(f"⚠️  AI generation failed: {e}")
            draft_reply = "Thanks for your message! I'll get back to you soon."
        
        # 7. CREATE MESSAGE DRAFT FOR APPROVAL
        message_draft = MessageDraft(chat_id, username, text, draft_reply, urgency, spam_analysis)
        
        # 8. CHECK IF AUTO-APPROVE
        should_auto, auto_reason = contact_manager.should_auto_approve(
            chat_id, username, urgency, spam_analysis, text
        )
        
        if should_auto:
            print(f"✨ AUTO-APPROVE: {auto_reason}")
            
            # Send message immediately
            success = send_telegram_message(chat_id, draft_reply)
            
            if success:
                message_draft.status = "sent_auto"
                add_to_history(chat_id, draft_reply, "outgoing")
                print(f"✅ Auto-sent reply: {draft_reply}")
            else:
                # If sending fails, add to pending for manual retry
                message_draft.status = "pending"
                print(f"⚠️  Auto-send failed, added to pending")
        else:
            print(f"⏳ Manual review required: {auto_reason}")
            message_draft.status = "pending"
        
        with message_lock:
            pending_messages.append(message_draft)
        
        # 9. LOG STATUS
        if spam_analysis['is_spam']:
            print(f"⚠️  SUSPICIOUS MESSAGE - Flagged for review")
            print(f"   Reasons: {', '.join(spam_analysis['reasons'])}")
        
        if not should_auto:
            print(f"🤖 Generated draft ({urgency} urgency): {draft_reply}")
            print(f"⏳ Awaiting approval (ID: {message_draft.id})")
        
        return jsonify({"ok": True})
        
    except Exception as e:
        print(f"❌ Error in webhook handler: {e}")
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get system statistics."""
    with message_lock:
        total = len(pending_messages)
        pending = len([m for m in pending_messages if m.status == "pending"])
        sent = len([m for m in pending_messages if m.status == "sent"])
        rejected = len([m for m in pending_messages if m.status == "rejected"])
    
    # Get spam stats
    spam_stats = spam_detector.get_spam_stats()
    
    return jsonify({
        "total": total,
        "pending": pending,
        "sent": sent,
        "rejected": rejected,
        "spam_detected": spam_stats["total_spam_detected"],
        "blocked_users": spam_stats["blocked_users"]
    })


@app.route('/api/report_spam/<message_id>', methods=['POST'])
def report_spam_endpoint(message_id):
    """Report a message as spam and block sender."""
    with message_lock:
        message_draft = next((msg for msg in pending_messages if msg.id == message_id), None)
        
        if not message_draft:
            return jsonify({"error": "Message not found"}), 404
        
        # Report sender
        is_blocked = spam_detector.report_spam(message_draft.chat_id, "User reported")
        message_draft.status = "spam"
        
        return jsonify({
            "success": True,
            "message": "Spam reported",
            "blocked": is_blocked
        })


@app.route('/api/spam_stats', methods=['GET'])
def spam_stats():
    """Get detailed spam statistics."""
    stats = spam_detector.get_spam_stats()
    return jsonify(stats)


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint for cloud deployment."""
    return jsonify({
        "status": "healthy",
        "service": "auto-reply-bot",
        "timestamp": datetime.now().isoformat()
    })


@app.route('/api/trusted_contacts', methods=['GET'])
def get_trusted_contacts():
    """Get trusted contacts statistics."""
    stats = contact_manager.get_stats()
    return jsonify(stats)


@app.route('/api/add_trusted', methods=['POST'])
def add_trusted_contact():
    """Add a contact to trusted list."""
    data = request.json
    chat_id = data.get('chat_id')
    username = data.get('username')
    trust_level = data.get('trust_level', 'medium')
    
    try:
        contact_manager.add_trusted_contact(chat_id, username, trust_level)
        return jsonify({"success": True, "message": f"Added to {trust_level} trust"})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route('/setup', methods=['GET'])
def setup_guide():
    """Show setup instructions."""
    return """
    <html>
    <head>
        <title>Setup Guide</title>
        <style>
            body { font-family: sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
            h1 { color: #333; }
            code { background: #f4f4f4; padding: 2px 6px; border-radius: 3px; }
            pre { background: #f4f4f4; padding: 15px; border-radius: 5px; overflow-x: auto; }
            .step { margin: 30px 0; padding: 20px; border-left: 4px solid #4CAF50; background: #f9f9f9; }
        </style>
    </head>
    <body>
        <h1>🤖 Auto-Reply Bot Setup</h1>
        
        <div class="step">
            <h2>Step 1: Create Telegram Bot (FREE!)</h2>
            <ol>
                <li>Open Telegram and search for <code>@BotFather</code></li>
                <li>Send <code>/newbot</code></li>
                <li>Choose a name and username for your bot</li>
                <li>Copy the bot token (looks like <code>123456:ABC-DEF...</code>)</li>
                <li>Add to your .env file: <code>TELEGRAM_BOT_TOKEN=your_token</code></li>
            </ol>
        </div>
        
        <div class="step">
            <h2>Step 2: Get Google Gemini API Key (FREE!)</h2>
            <ol>
                <li>Go to <a href="https://makersuite.google.com/app/apikey">Google AI Studio</a></li>
                <li>Click "Get API Key"</li>
                <li>Create a new API key</li>
                <li>Add to your .env file: <code>GEMINI_API_KEY=your_key</code></li>
            </ol>
        </div>
        
        <div class="step">
            <h2>Step 3: Set Webhook</h2>
            <ol>
                <li>Run ngrok: <code>ngrok http 5000</code></li>
                <li>Copy the HTTPS URL (e.g., https://abc123.ngrok.io)</li>
                <li>Visit this URL in your browser:</li>
            </ol>
            <pre>https://api.telegram.org/bot&lt;YOUR_BOT_TOKEN&gt;/setWebhook?url=&lt;YOUR_NGROK_URL&gt;/telegram/webhook</pre>
            <p>Example:</p>
            <pre>https://api.telegram.org/bot123456:ABC-DEF/setWebhook?url=https://abc123.ngrok.io/telegram/webhook</pre>
        </div>
        
        <div class="step">
            <h2>Step 4: Test It!</h2>
            <ol>
                <li>Open Telegram and find your bot</li>
                <li>Send a message to your bot</li>
                <li>Check the dashboard at <a href="/">http://localhost:5000</a></li>
                <li>Approve and send the reply!</li>
            </ol>
        </div>
        
        <p><a href="/">← Back to Dashboard</a></p>
    </body>
    </html>
    """


if __name__ == '__main__':
    print("🚀 Starting Auto-Reply Telegram Bot")
    print("="*60)
    print("✅ Using FREE services:")
    print("   - Telegram Bot API (messages)")
    print("   - Google Gemini AI (drafts)")
    print("="*60)
    print("📍 Dashboard: http://localhost:5000")
    print("📍 Setup Guide: http://localhost:5000/setup")
    print("📍 Telegram Webhook: /telegram/webhook")
    print("="*60)
    
    # Run Flask app
    app.run(host='0.0.0.0', port=5000, debug=True)
