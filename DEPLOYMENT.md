# Auto-Reply Bot - Cloud Deployment Guide

## 🚀 Quick Deploy to Railway (Recommended)

Railway offers free tier with:
- 500 hours/month execution time
- Persistent storage
- Automatic HTTPS
- No credit card required initially

### Step 1: Prepare for Deployment

1. **Push to GitHub** (if not already):
```bash
cd "/Users/alishasingh/Project Logistics/auto-reply-sms"
git init
git add .
git commit -m "Auto-reply bot with spam detection"
gh repo create auto-reply-bot --public
git push -u origin main
```

### Step 2: Deploy to Railway

1. Go to [railway.app](https://railway.app)
2. Click "Start a New Project"
3. Choose "Deploy from GitHub repo"
4. Select your `auto-reply-bot` repository
5. Railway will auto-detect Flask and deploy

### Step 3: Add Environment Variables

In Railway dashboard, add these variables:
```
TELEGRAM_BOT_TOKEN=your_bot_token_here
GEMINI_API_KEY=your_gemini_api_key_here
FLASK_SECRET_KEY=your_random_secret_key_here
```

### Step 4: Get Your Public URL

1. Railway will generate a public URL (e.g., `https://auto-reply-bot-production.up.railway.app`)
2. Copy this URL

### Step 5: Update Telegram Webhook

Visit this URL in your browser (replace with your values):
```
https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook?url=<YOUR_RAILWAY_URL>/telegram/webhook
```

Example:
```
https://api.telegram.org/bot123456:ABC-DEF/setWebhook?url=https://auto-reply-bot-production.up.railway.app/telegram/webhook
```

### Step 6: Configure Trusted Contacts

1. Open `trusted_contacts.json` in your repository
2. Add trusted contact chat IDs or usernames:
```json
{
  "trusted_contacts": {
    "high_trust": [
      "your_friend_username",
      "123456789"
    ],
    "medium_trust": []
  }
}
```

3. Commit and push changes - Railway will auto-redeploy

---

## Alternative: Deploy to Render

Render also offers free tier with similar features.

### Steps:

1. Go to [render.com](https://render.com)
2. Create new "Web Service"
3. Connect your GitHub repo
4. Render will auto-detect with `render.yaml`
5. Add environment variables in Render dashboard
6. Deploy and get public URL
7. Update Telegram webhook with Render URL

---

## Auto-Approve Configuration

### How It Works

1. **Unknown senders** → Always require manual review
2. **High trust contacts** → Auto-approve (if safe)
3. **Medium trust contacts** → Require review by default
4. **Spam-flagged messages** → Always require review
5. **High urgency messages** → Require review by default

### Safety Checks

Even for trusted contacts, auto-approve is disabled if:
- Message contains sensitive keywords (money, password, account)
- Urgency is HIGH
- Spam is flagged
- Contains suspicious patterns

### Adding Trusted Contacts

**Method 1: Via API** (after deployment)
```bash
curl -X POST https://your-app.railway.app/api/add_trusted \
  -H "Content-Type: application/json" \
  -d '{
    "chat_id": "123456789",
    "username": "friend",
    "trust_level": "high"
  }'
```

**Method 2: Edit config file**
Edit `trusted_contacts.json` and push to GitHub (Railway auto-redeploys)

### Trust Levels

- **high**: Auto-approve LOW and MEDIUM urgency messages (if not spam)
- **medium**: Requires manual review (safer default)

---

## Testing Auto-Approve

1. Add yourself to `high_trust` in config
2. Send a test message to your bot: "Hey, how are you?"
3. Check Railway logs - should see: 
```
✨ AUTO-APPROVE: Trusted contact (high) - auto-approved
✅ Auto-sent reply: I'm doing well, thanks! How about you?
```

4. No manual approval needed!

---

## Monitoring

### Check Health

Visit `https://your-app.railway.app/health` - should return:
```json
{
  "status": "healthy",
  "service": "auto-reply-bot",
  "timestamp": "2026-02-09T..."
}
```

### View Logs

**Railway**: Click your service → Deployments → View logs

**Render**: Dashboard → Logs tab

### Check Stats

Visit `https://your-app.railway.app/api/stats`:
```json
{
  "total": 25,
  "pending": 2,
  "sent": 20,
  "rejected": 1,
  "spam_detected": 2,
  "blocked_users": 0
}
```

---

## Free Tier Limits

### Railway Free Tier
- **500 execution hours/month** (~20 days of 24/7 uptime)
- **1GB RAM**
- **1GB storage**
- **100GB bandwidth**

### Gemini API Free Tier
- **60 requests/minute**
- **100,000 requests/day**
- More than enough for personal use

### Telegram Bot API
- **Unlimited messages (forever free!)**

---

## Troubleshooting

**Problem**: Webhook not working
- **Solution**: Check Railway logs for errors, verify webhook URL is correct

**Problem**: Auto-approve not working
- **Solution**: Check `trusted_contacts.json` has correct chat IDs, check logs for "AUTO-APPROVE" messages

**Problem**: Bot responds twice
- **Solution**: Old webhook still active, delete old webhook:
```
https://api.telegram.org/bot<TOKEN>/deleteWebhook
```

**Problem**: Database resets on redeploy
- **Solution**: Railway persists SQLite file automatically, but Render free tier doesn't. Use Railway.

---

## Cost Estimate

✅ **Total monthly cost: $0.00**

All services remain free as long as:
- Railway usage < 500 hours/month
- Gemini API < 60 req/min
- You're using free tiers

---

## Next Steps

1. ✅ Deploy to Railway
2. ✅ Set environment variables
3. ✅ Update webhook
4. ✅ Add trusted contacts
5. ✅ Test auto-approve
6. 🎉 Enjoy 24/7 automated replies!

---

# Production Checklist

- [ ] Bot deployed to Railway/Render
- [ ] Environment variables configured
- [ ] Webhook URL updated
- [ ] Trusted contacts added
- [ ] Health check working (`/health`)
- [ ] Auto-approve tested with trusted contact
- [ ] Spam detection tested
- [ ] Logs monitoring setup

**Your bot is now fully automated and running 24/7 in the cloud!** 🎉
