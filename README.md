# 🤖 Auto-Reply Telegram Bot

**100% FREE** auto-reply system with AI-powered draft generation and human-in-the-loop approval.

✨ **No credit card, no paid services, no phone costs!**

## 🆓 Free Services Used

- **Telegram Bot API** - Unlimited free messages
- **Google Gemini AI** - Free tier with generous limits  
- No SMS costs, no subscriptions!

## ⚡ Quick Start (5 Minutes!)

### Step 1: Create Telegram Bot

1. Open Telegram and search for `@BotFather`
2. Send `/newbot` command
3. Choose a name (e.g., "My Auto Reply Bot")
4. Choose a username (e.g., "my_autoreply_bot")
5. **Copy the bot token** (looks like `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### Step 2: Get Free Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Click "Get API Key"
3. Create a new API key (or use existing)
4. **Copy the API key**

### Step 3: Install & Configure

```bash
# Navigate to project
cd "/Users/alishasingh/Project Logistics/auto-reply-sms"

# Run setup
./setup.sh

# Edit .env file
nano .env
# Add your:
# - TELEGRAM_BOT_TOKEN=<your_bot_token>
# - GEMINI_API_KEY=<your_api_key>
```

### Step 4: Run the App

```bash
# Activate virtual environment
source venv/bin/activate

# Start server
python app.py
```

You'll see:
```
🚀 Starting Auto-Reply Telegram Bot
============================================================
✅ Using FREE services:
   - Telegram Bot API (messages)
   - Google Gemini AI (drafts)
============================================================
📍 Dashboard: http://localhost:5000
```

### Step 5: Set Up Webhook (ngrok)

**Terminal 2:**
```bash
# Install ngrok (one time)
brew install ngrok

# Start ngrok
ngrok http 5000
```

Copy the HTTPS URL from ngrok (e.g., `https://abc123.ngrok.io`)

**Set Telegram Webhook:**

Visit this URL in your browser (replace with your values):
```
https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook?url=<YOUR_NGROK_URL>/telegram/webhook
```

Example:
```
https://api.telegram.org/bot123456:ABCdef/setWebhook?url=https://abc123.ngrok.io/telegram/webhook
```

You should see: `{"ok":true,"result":true,"description":"Webhook was set"}`

### Step 6: Test It! 🎉

1. Open Telegram on your phone
2. Search for your bot (e.g., `@my_autoreply_bot`)
3. Send a message: "Hey, how are you?"
4. Check the dashboard at **http://localhost:5000**
5. See the AI-generated draft reply
6. Edit if needed, then click "✓ Send Reply"
7. Check Telegram - you got a reply!

## 🎯 How It Works

```
You receive message on Telegram
         ↓
Telegram forwards to your webhook
         ↓
AI (Gemini) generates draft reply
         ↓
Dashboard shows draft for your approval
         ↓
You approve/edit/reject
         ↓
Reply sent via Telegram
```

## 🎨 Features

- ✅ **AI Draft Generation** - Context-aware replies using Gemini
- ✅ **Urgency Detection** - Auto-flags emergency messages  
- ✅ **Beautiful Dashboard** - Modern dark theme UI
- ✅ **Edit Before Sending** - Modify AI drafts
- ✅ **Conversation History** - Maintains context
- ✅ **Real-time Updates** - Dashboard auto-refreshes
- ✅ **100% Free** - No costs whatsoever!

## 📱 Dashboard

Open **http://localhost:5000** to see:
- Pending messages awaiting approval
- AI-generated draft replies
- Urgency levels (HIGH/MEDIUM/LOW)
- Statistics (pending, sent, rejected)

## 🆘 Troubleshooting

**Bot not responding?**
- Check webhook is set: Visit `https://api.telegram.org/bot<TOKEN>/getWebhookInfo`
- Verify ngrok is running
- Check Flask app logs

**AI not generating good replies?**
- It uses conversation history for context
- Gets better as you use it more
- Free tier works great for personal use

**Dashboard not updating?**
- Check Flask app is running on port 5000
- Try refreshing the page
- Check browser console for errors

## 🚀 Production Deployment (Optional)

For permanent deployment without ngrok:

1. Deploy to **Railway** or **Render** (both have free tiers)
2. Set environment variables in hosting dashboard
3. Update Telegram webhook to your production URL

Example with Railway:
```bash
railway up
railway variables set TELEGRAM_BOT_TOKEN=your_token
railway variables set GEMINI_API_KEY=your_key
```

Then set webhook to: `https://your-app.railway.app/telegram/webhook`

## 💡 Pro Tips

- **Urgency Keywords**: "urgent", "emergency", "ASAP" get flagged as HIGH
- **Edit Freely**: You can completely rewrite AI drafts before sending
- **Conversation Context**: Bot remembers last 5 messages per chat
- **Reject Spam**: Click reject for unwanted messages

## 📊 Costs Breakdown

| Service | Cost | Limits |
|---------|------|--------|
| Telegram Bot API | **$0** | Unlimited messages |
| Google Gemini API | **$0** | 60 requests/minute (free tier) |
| Flask Server | **$0** | (runs on your computer) |
| ngrok | **$0** | (free tier sufficient) |
| **Total** | **$0** | 🎉 |

## 🔐 Privacy & Security

- Messages processed locally on your computer
- No data shared with third parties (except Telegram/Google APIs)
- Add `.env` to `.gitignore` (already done)
- For production: add authentication to dashboard

## 📚 Files

```
auto-reply-sms/
├── app.py                 # Main Flask app (Telegram + Gemini)
├── templates/
│   └── dashboard.html     # Web dashboard
├── requirements.txt       # Python packages
├── .env.example          # Config template
├── setup.sh              # Auto setup script
└── README.md             # This file
```

## 🎓 Tech Stack

- **Backend**: Flask (Python)
- **AI**: Google Gemini Pro
- **Messaging**: Telegram Bot API
- **Frontend**: Vanilla HTML/CSS/JavaScript

## ✅ Requirements

- Python 3.8+
- Internet connection
- Telegram account (free)
- Google account (free)

---

**Made with ❤️ using 100% free, open technologies**

No subscriptions. No credit cards. No hidden costs. Ever. 🎉
