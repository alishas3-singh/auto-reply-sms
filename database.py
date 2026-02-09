"""
Database models for persistent storage.
Uses SQLite for simplicity and Railway/Render compatibility.
"""

import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
import json


class Database:
    """Simple SQLite database for message and contact persistence."""
    
    def __init__(self, db_file: str = "auto_reply.db"):
        """Initialize database connection."""
        self.db_file = db_file
        self.init_db()
    
    def init_db(self):
        """Create tables if they don't exist."""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        # Messages table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                chat_id TEXT NOT NULL,
                username TEXT,
                message_body TEXT,
                draft_reply TEXT,
                urgency TEXT,
                spam_analysis TEXT,
                status TEXT,
                timestamp TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Conversation history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversation_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id TEXT NOT NULL,
                message TEXT,
                direction TEXT,
                timestamp TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create index for fast lookups
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_chat_id ON messages(chat_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_status ON messages(status)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_conv_chat_id ON conversation_history(chat_id)')
        
        conn.commit()
        conn.close()
    
    def save_message(self, message_draft):
        """Save a message draft to database."""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO messages 
            (id, chat_id, username, message_body, draft_reply, urgency, spam_analysis, status, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            message_draft.id,
            message_draft.chat_id,
            message_draft.username,
            message_draft.message_body,
            message_draft.draft_reply,
            message_draft.urgency,
            json.dumps(message_draft.spam_analysis),
            message_draft.status,
            message_draft.timestamp
        ))
        
        conn.commit()
        conn.close()
    
    def update_message_status(self, message_id: str, status: str):
        """Update message status."""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        cursor.execute('UPDATE messages SET status = ? WHERE id = ?', (status, message_id))
        
        conn.commit()
        conn.close()
    
    def get_pending_messages(self) -> List[Dict]:
        """Get all pending messages."""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM messages WHERE status = "pending" ORDER BY timestamp DESC')
        rows = cursor.fetchall()
        
        messages = []
        for row in rows:
            messages.append({
                "id": row[0],
                "chat_id": row[1],
                "username": row[2],
                "message": row[3],
                "draft": row[4],
                "urgency": row[5],
                "spam_analysis": json.loads(row[6]) if row[6] else {},
                "status": row[7],
                "timestamp": row[8]
            })
        
        conn.close()
        return messages
    
    def get_conversation_history(self, chat_id: str, limit: int = 5) -> List[Dict]:
        """Get conversation history for a chat."""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT message, direction, timestamp 
            FROM conversation_history 
            WHERE chat_id = ? 
            ORDER BY created_at DESC 
            LIMIT ?
        ''', (chat_id, limit))
        
        rows = cursor.fetchall()
        conn.close()
        
        history = []
        for row in reversed(rows):  # Reverse to get chronological order
            history.append({
                "message": row[0],
                "direction": row[1],
                "timestamp": row[2]
            })
        
        return history
    
    def add_to_history(self, chat_id: str, message: str, direction: str):
        """Add message to conversation history."""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO conversation_history (chat_id, message, direction, timestamp)
            VALUES (?, ?, ?, ?)
        ''', (chat_id, message, direction, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
    
    def get_stats(self) -> Dict:
        """Get message statistics."""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM messages')
        total = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM messages WHERE status = "pending"')
        pending = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM messages WHERE status = "sent" OR status = "sent_auto"')
        sent = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM messages WHERE status = "rejected"')
        rejected = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM messages WHERE status = "sent_auto"')
        auto_sent = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "total": total,
            "pending": pending,
            "sent": sent,
            "rejected": rejected,
            "auto_sent": auto_sent
        }
