#!/usr/bin/env python3
"""
Trusted Contact Manager
Handles contact trust levels and auto-approval decisions.
"""

import json
import os
from typing import Dict, Optional, Tuple


class ContactManager:
    """Manage trusted contacts and auto-approval logic."""
    
    def __init__(self, config_file: str = "trusted_contacts.json"):
        """Initialize contact manager with config file."""
        self.config_file = config_file
        self.config = self._load_config()
        
    def _load_config(self) -> Dict:
        """Load trusted contacts configuration."""
        if not os.path.exists(self.config_file):
            # Return default config
            return {
                "trusted_contacts": {
                    "high_trust": [],
                    "medium_trust": []
                },
                "auto_approve_settings": {
                    "enabled": True,
                    "high_trust_auto_approve": True,
                    "medium_trust_auto_approve": False,
                    "max_urgency_auto_approve": "MEDIUM",
                    "require_review_if_spam_flagged": True,
                    "require_review_if_contains_keywords": []
                }
            }
        
        try:
            with open(self.config_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️  Error loading config: {e}")
            return self._load_config.__defaults__[0]
    
    def save_config(self):
        """Save current configuration to file."""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            print(f"❌ Error saving config: {e}")
    
    def get_trust_level(self, chat_id: str, username: str = None) -> Optional[str]:
        """
        Get trust level for a contact.
        
        Returns: "high", "medium", or None (unknown)
        """
        contacts = self.config.get("trusted_contacts", {})
        
        # Check high trust
        if chat_id in contacts.get("high_trust", []):
            return "high"
        if username and username in contacts.get("high_trust", []):
            return "high"
        
        # Check medium trust
        if chat_id in contacts.get("medium_trust", []):
            return "medium"
        if username and username in contacts.get("medium_trust", []):
            return "medium"
        
        return None
    
    def add_trusted_contact(self, chat_id: str, username: str = None, trust_level: str = "medium"):
        """Add a contact to trusted list."""
        if trust_level not in ["high", "medium"]:
            raise ValueError("trust_level must be 'high' or 'medium'")
        
        key = f"{trust_level}_trust"
        if "trusted_contacts" not in self.config:
            self.config["trusted_contacts"] = {"high_trust": [], "medium_trust": []}
        
        if chat_id not in self.config["trusted_contacts"][key]:
            self.config["trusted_contacts"][key].append(chat_id)
            self.save_config()
            print(f"✅ Added {chat_id} to {trust_level} trust contacts")
    
    def should_auto_approve(
        self,
        chat_id: str,
        username: str,
        urgency: str,
        spam_analysis: Dict,
        message_text: str
    ) -> Tuple[bool, str]:
        """
        Determine if message should be auto-approved.
        
        Returns:
            (should_approve, reason)
        """
        settings = self.config.get("auto_approve_settings", {})
        
        # Check if auto-approve is enabled
        if not settings.get("enabled", True):
            return False, "Auto-approve disabled"
        
        # Get trust level
        trust_level = self.get_trust_level(chat_id, username)
        
        if trust_level is None:
            return False, "Unknown sender - requires review"
        
        # Check if trust level allows auto-approve
        if trust_level == "high" and not settings.get("high_trust_auto_approve", True):
            return False, "High trust auto-approve disabled"
        
        if trust_level == "medium" and not settings.get("medium_trust_auto_approve", False):
            return False, "Medium trust requires review"
        
        # Check spam flag
        if spam_analysis.get("is_spam") and settings.get("require_review_if_spam_flagged", True):
            return False, "Spam flagged - requires review"
        
        # Check urgency level
        max_urgency = settings.get("max_urgency_auto_approve", "MEDIUM")
        urgency_levels = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}
        
        if urgency_levels.get(urgency, 0) > urgency_levels.get(max_urgency, 1):
            return False, f"Urgency {urgency} > {max_urgency} - requires review"
        
        # Check sensitive keywords
        sensitive_keywords = settings.get("require_review_if_contains_keywords", [])
        message_lower = message_text.lower()
        
        for keyword in sensitive_keywords:
            if keyword.lower() in message_lower:
                return False, f"Contains sensitive keyword: {keyword}"
        
        # All checks passed
        return True, f"Trusted contact ({trust_level}) - auto-approved"
    
    def get_stats(self) -> Dict:
        """Get contact statistics."""
        contacts = self.config.get("trusted_contacts", {})
        return {
            "high_trust_count": len(contacts.get("high_trust", [])),
            "medium_trust_count": len(contacts.get("medium_trust", [])),
            "total_trusted": len(contacts.get("high_trust", [])) + len(contacts.get("medium_trust", [])),
            "auto_approve_enabled": self.config.get("auto_approve_settings", {}).get("enabled", True)
        }


if __name__ == "__main__":
    # Test the contact manager
    manager = ContactManager()
    
    print("🧪 Contact Manager Test Suite")
    print("="*70)
    
    # Add test contact
    manager.add_trusted_contact("123456789", "friend1", "high")
    
    # Test scenarios
    test_cases = [
        {
            "name": "Trusted high contact, low urgency",
            "chat_id": "123456789",
            "username": "friend1",
            "urgency": "LOW",
            "spam": {"is_spam": False},
            "message": "Hey, how are you?"
        },
        {
            "name": "Unknown sender",
            "chat_id": "999999999",
            "username": "stranger",
            "urgency": "LOW",
            "spam": {"is_spam": False},
            "message": "Hi there!"
        },
        {
            "name": "Trusted contact but spam flagged",
            "chat_id": "123456789",
            "username": "friend1",
            "urgency": "LOW",
            "spam": {"is_spam": True},
            "message": "Check this out!"
        },
        {
            "name": "Trusted contact but high urgency",
            "chat_id": "123456789",
            "username": "friend1",
            "urgency": "HIGH",
            "spam": {"is_spam": False},
            "message": "URGENT: Need your help!"
        },
    ]
    
    for test in test_cases:
        print(f"\n📝 Test: {test['name']}")
        should_approve, reason = manager.should_auto_approve(
            test["chat_id"],
            test["username"],
            test["urgency"],
            test["spam"],
            test["message"]
        )
        print(f"   Auto-approve: {should_approve}")
        print(f"   Reason: {reason}")
    
    print("\n" + "="*70)
    print("📊 Contact Statistics:")
    stats = manager.get_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")
