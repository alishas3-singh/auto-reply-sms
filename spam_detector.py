#!/usr/bin/env python3
"""
Spam Detection Module
Analyzes incoming messages for spam patterns and automatically flags suspicious content.
"""

import re
from typing import Dict, List, Tuple
from datetime import datetime


class SpamDetector:
    """Detect and classify spam messages with automatic flagging."""
    
    # Common spam indicators
    SPAM_KEYWORDS = [
        'winner', 'congratulations', 'claim your prize', 'free money',
        'click here', 'limited time', 'act now', 'viagra', 'casino',
        'lottery', 'inheritance', 'nigerian prince', 'bitcoin giveaway',
        'crypto', 'investment opportunity', 'double your money',
        'work from home', 'make money fast', 'MLM', 'multi-level'
    ]
    
    PHISHING_PATTERNS = [
        r'bit\.ly',
        r'tinyurl\.com',
        r'verify.+account',
        r'suspended.+account',
        r'confirm.+identity',
        r'update.+payment',
        r'click.+link.+urgent'
    ]
    
    SUSPICIOUS_CHARS = ['💰', '💵', '💸', '🤑', '💎', '🚀', '📈', '💯']
    
    def __init__(self):
        """Initialize spam detector with tracking."""
        self.spam_log = []
        self.user_reports = {}
    
    def analyze(self, message: str, sender: str) -> Dict:
        """
        Analyze a message for spam indicators.
        
        Returns:
            Dict with spam_score, is_spam, reasons, and confidence
        """
        score = 0
        reasons = []
        
        message_lower = message.lower()
        
        # 1. Check for spam keywords
        keyword_count = sum(1 for kw in self.SPAM_KEYWORDS if kw in message_lower)
        if keyword_count > 0:
            score += keyword_count * 2
            reasons.append(f"Spam keywords found ({keyword_count})")
        
        # 2. Check for phishing patterns
        for pattern in self.PHISHING_PATTERNS:
            if re.search(pattern, message_lower):
                score += 3
                reasons.append(f"Phishing pattern detected")
                break
        
        # 3. Check for excessive links
        link_count = len(re.findall(r'http[s]?://|www\.', message))
        if link_count >= 3:
            score += 2
            reasons.append(f"Multiple links ({link_count})")
        elif link_count >= 1:
            score += 1
        
        # 4. Check for suspicious characters/emojis
        suspicious_emoji_count = sum(1 for char in message if char in self.SUSPICIOUS_CHARS)
        if suspicious_emoji_count >= 3:
            score += 2
            reasons.append(f"Excessive money emojis ({suspicious_emoji_count})")
        
        # 5. Check for ALL CAPS messages
        if len(message) > 20 and message.isupper():
            score += 2
            reasons.append("ALL CAPS message")
        
        # 6. Check message length (spam is often very short or very long)
        if len(message) > 500:
            score += 1
            reasons.append("Unusually long message")
        
        # 7. Check for excessive punctuation
        exclamation_count = message.count('!')
        if exclamation_count >= 5:
            score += 1
            reasons.append(f"Excessive exclamation marks ({exclamation_count})")
        
        # 8. Check sender history
        if sender in self.user_reports and self.user_reports[sender] >= 2:
            score += 5
            reasons.append("Previously reported sender")
        
        # Classify
        if score >= 8:
            classification = "SPAM"
            confidence = "HIGH"
        elif score >= 5:
            classification = "LIKELY_SPAM"
            confidence = "MEDIUM"
        elif score >= 2:
            classification = "SUSPICIOUS"
            confidence = "LOW"
        else:
            classification = "LEGITIMATE"
            confidence = "HIGH"
        
        result = {
            "spam_score": score,
            "classification": classification,
            "confidence": confidence,
            "is_spam": classification in ["SPAM", "LIKELY_SPAM"],
            "reasons": reasons,
            "timestamp": datetime.now().isoformat()
        }
        
        # Log if spam
        if result["is_spam"]:
            self.log_spam(sender, message, result)
        
        return result
    
    def log_spam(self, sender: str, message: str, analysis: Dict):
        """Log spam message for review."""
        self.spam_log.append({
            "sender": sender,
            "message": message[:100],  # Truncate for safety
            "analysis": analysis,
            "timestamp": datetime.now().isoformat()
        })
        
        # Keep only last 100 spam messages
        if len(self.spam_log) > 100:
            self.spam_log = self.spam_log[-100:]
    
    def report_spam(self, sender: str, reason: str = "User reported"):
        """Manually report a sender as spam."""
        if sender not in self.user_reports:
            self.user_reports[sender] = 0
        
        self.user_reports[sender] += 1
        
        print(f"📊 Spam report filed against {sender}")
        print(f"   Total reports: {self.user_reports[sender]}")
        
        # Auto-block after 3 reports
        if self.user_reports[sender] >= 3:
            print(f"🚫 Sender auto-blocked after {self.user_reports[sender]} reports")
            return True
        
        return False
    
    def is_blocked(self, sender: str) -> bool:
        """Check if sender is blocked."""
        return self.user_reports.get(sender, 0) >= 3
    
    def get_spam_stats(self) -> Dict:
        """Get spam detection statistics."""
        return {
            "total_spam_detected": len(self.spam_log),
            "blocked_users": len([s for s, count in self.user_reports.items() if count >= 3]),
            "reported_users": len(self.user_reports),
            "recent_spam": self.spam_log[-5:] if self.spam_log else []
        }
    
    def should_auto_reject(self, analysis: Dict) -> bool:
        """Determine if message should be auto-rejected without human review."""
        # Auto-reject only HIGH confidence SPAM
        return (
            analysis["classification"] == "SPAM" and 
            analysis["confidence"] == "HIGH" and
            analysis["spam_score"] >= 10
        )


def main():
    """Test spam detection."""
    detector = SpamDetector()
    
    test_messages = [
        ("🎉 CONGRATULATIONS! You've WON $10,000! Click here NOW: http://bit.ly/scam123 💰💰💰",
         "Obvious spam"),
        ("Hey, want to grab coffee tomorrow?",
         "Legitimate message"),
        ("URGENT! Your account has been suspended. Verify your identity here: http://fake-bank.com",
         "Phishing attempt"),
        ("Check out my new crypto investment opportunity! 🚀📈 Double your money in 24 hours!!! http://scam1.com http://scam2.com http://scam3.com",
         "Crypto scam"),
        ("Thanks for your help yesterday!",
         "Legitimate thank you"),
    ]
    
    print("🧪 Spam Detection Test Suite")
    print("="*70)
    
    for msg, description in test_messages:
        print(f"\n📝 Test: {description}")
        print(f"   Message: \"{msg[:60]}{'...' if len(msg) > 60 else ''}\"")
        
        result = detector.analyze(msg, "+15551234567")
        
        print(f"   Classification: {result['classification']} ({result['confidence']} confidence)")
        print(f"   Spam Score: {result['spam_score']}")
        if result['reasons']:
            print(f"   Reasons: {', '.join(result['reasons'])}")
        print(f"   Auto-reject: {detector.should_auto_reject(result)}")
    
    print("\n" + "="*70)
    print("📊 Spam Statistics:")
    stats = detector.get_spam_stats()
    print(f"   Total spam detected: {stats['total_spam_detected']}")
    print(f"   Blocked users: {stats['blocked_users']}")


if __name__ == "__main__":
    main()
