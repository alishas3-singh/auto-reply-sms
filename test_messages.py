#!/usr/bin/env python3
"""
Test script for Telegram Bot
Helps you verify your bot setup is working correctly.
"""

import requests
import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

if not TELEGRAM_BOT_TOKEN:
    print("❌ Error: TELEGRAM_BOT_TOKEN not found in .env file")
    print("Please add TELEGRAM_BOT_TOKEN=your_token to your .env file")
    exit(1)

API_URL = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"


def test_bot_info():
    """Test if bot token is valid."""
    print("1️⃣  Testing bot token...")
    
    try:
        response = requests.get(f"{API_URL}/getMe")
        data = response.json()
        
        if data.get('ok'):
            bot_info = data['result']
            print(f"   ✅ Bot is valid!")
            print(f"   📱 Bot name: {bot_info.get('first_name')}")
            print(f"   🔗 Username: @{bot_info.get('username')}")
            return True
        else:
            print(f"   ❌ Error: {data.get('description')}")
            return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_webhook_info():
    """Check webhook configuration."""
    print("\n2️⃣  Checking webhook status...")
    
    try:
        response = requests.get(f"{API_URL}/getWebhookInfo")
        data = response.json()
        
        if data.get('ok'):
            info = data['result']
            webhook_url = info.get('url')
            
            if webhook_url:
                print(f"   ✅ Webhook is set!")
                print(f"   🔗 URL: {webhook_url}")
                print(f"   📊 Pending updates: {info.get('pending_update_count', 0)}")
                
                if info.get('last_error_message'):
                    print(f"   ⚠️  Last error: {info.get('last_error_message')}")
            else:
                print("   ⚠️  No webhook set yet")
                print("   💡 You need to set a webhook to receive messages")
                print("   📖 See README.md for instructions")
            
            return True
        else:
            print(f"   ❌ Error: {data.get('description')}")
            return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def send_test_message(chat_id):
    """Send a test message."""
    print("\n3️⃣  Sending test message...")
    
    if not chat_id:
        print("   ⏭️  Skipped (no chat ID provided)")
        return False
    
    try:
        response = requests.post(
            f"{API_URL}/sendMessage",
            json={
                "chat_id": chat_id,
                "text": "🤖 Test message from Auto-Reply Bot!"
            }
        )
        data = response.json()
        
        if data.get('ok'):
            print("   ✅ Test message sent successfully!")
            return True
        else:
            print(f"   ❌ Error: {data.get('description')}")
            return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def main():
    print("🧪 Telegram Bot Testing Utility")
    print("="*60)
    
    # Test 1: Bot info
    if not test_bot_info():
        print("\n❌ Bot token test failed. Please check your TELEGRAM_BOT_TOKEN")
        return
    
    # Test 2: Webhook info
    test_webhook_info()
    
    # Test 3: Optional - send test message
    print("\n" + "="*60)
    print("Optional: Send a test message to verify bot is working")
    chat_id = input("Enter your Telegram chat ID (or press Enter to skip): ").strip()
    
    if chat_id:
        send_test_message(chat_id)
    
    print("\n" + "="*60)
    print("✅ Testing complete!")
    print("\n📖 Next steps:")
    print("1. Make sure ngrok is running: ngrok http 5000")
    print("2. Set webhook URL (see README.md)")
    print("3. Send a message to your bot on Telegram")
    print("4. Check the dashboard at http://localhost:5000")


if __name__ == "__main__":
    main()
