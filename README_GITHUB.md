# Auto-Reply Bot - Automated Telegram Responses

🤖 **100% Free** automated reply system with AI-powered spam detection and trusted contact auto-approval.

## 🌟 Features

- ✅ **Auto-reply to trusted contacts** (no manual approval needed!)
- ✅ **Spam detection** with auto-blocking
- ✅ **AI-powered drafts** using Google Gemini
- ✅ **Web dashboard** for message review
- ✅ **Zero cost** - free services only

## 🚀 Quick Start

See [DEPLOYMENT.md](./DEPLOYMENT.md) for full deployment guide.

### Local Development

1. **Clone and setup**:
```bash
git clone https://github.com/yourusername/auto-reply-bot.git
cd auto-reply-bot
./setup.sh
```

2. **Configure** `.env`:
```bash
cp .env.example .env
# Add your API keys
```

3. **Run**:
```bash
python app.py
```

## 🏗️ Architecture

- **Telegram Bot API** - Message handling (free)
- **Google Gemini AI** - Draft generation (free)
- **Flask** - Web server
- **SQLite** - Message persistence

## 📊 Assignment Requirements

This project fulfills MSIS 549 HW2 requirements:
- ✅ 4 distinct components
- ✅ Spam detection with auto-flagging
- ✅ Error handling & fallbacks
- ✅ Benchmark suite (100% spam accuracy)
- ✅ Complete documentation

See [ASSIGNMENT.md](./ASSIGNMENT.md) for full details.

## 📁 Project Structure

```
├── app.py                    # Main Flask application
├── spam_detector.py          # Spam detection module
├── contact_manager.py        # Trust level system
├── database.py               # SQLite persistence
├── templates/
│   └── dashboard.html        # Web UI
├── trusted_contacts.json     # Contact configuration
├── DEPLOYMENT.md             # Deploy guide
└── ASSIGNMENT.md             # Assignment documentation
```

## 💡 Usage

1. **Add trusted contacts** in `trusted_contacts.json`
2. **Deploy to Railway** (see DEPLOYMENT.md)
3. **Set webhook** to your Railway URL
4. **Auto-replies sent** to trusted contacts!

## 📈 Performance

- **Cost**: $0.00/month
- **Spam detection**: 100% accuracy
- **AI quality**: 4.6/5 average
- **Time savings**: 75% per message

## 📄 License

MIT License - feel free to use and modify!

## 🙏 Acknowledgments

Built for MSIS 549 - Advanced AI Agents course.
