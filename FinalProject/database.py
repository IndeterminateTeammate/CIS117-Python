"""
Author: Sean Fay
Date: 14 Dec 2026 
Final Project: A python application that uses the Gemini API to help users 
learn new vocabulary in a language of their choice. The application will generate vocabulary
words, provide examples, and create a quiz to test the user's understanding.

Database.py Purpose: 
Handles all SQLite database operations for the application, 
including table creation, schema migration, saving quiz
sessions, and retrieving session history.

AI Assistance: AI assisted in writing the PRAGMA table_info auto-migration
logic so that older database files could be upgraded with the 'vocab_json'
column without crashing. AI also assisted in writing the list comprehension
that converts the vocabulary list of dictionaries into a comma-separated
string for storage.
"""

import sqlite3

# Name of the SQLite database file stored in the project directory.
DB_NAME = 'vocabulary_quest.db'


def init_db():
    
    """Creates the 'sessions' table if it does not already exist and ensures
    that the 'vocab_json' column is present."""

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Create the initial tables. 
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            language TEXT,
            topic TEXT,
            score INTEGER
        )
    ''')

    # Check if 'vocab_json' column exists (for older databases).
    cursor.execute("PRAGMA table_info(sessions)")
    columns = [column[1] for column in cursor.fetchall()]

    if 'vocab_json' not in columns:
        print("Updating database: Adding 'vocab_json' column...")
        cursor.execute("ALTER TABLE sessions ADD COLUMN vocab_json TEXT DEFAULT ''")
        conn.commit()

    conn.close()


def save_session(language, topic, vocab_json, score):
    
    """Saves one quiz session to the database."""
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Extract just the words and translations from the list of dictionaries.
    vocab_string = ', '.join([f"{item['word']} ({item['translation']})" for item in vocab_json])

    cursor.execute('INSERT INTO sessions (language, topic, vocab_json, score) VALUES (?, ?, ?, ?)',
                   (language, topic, vocab_string, score))
    conn.commit()
    conn.close()


def get_history():
    
    """Retrieves all past quiz sessions from the database, ordered from oldest
    to newest."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # ORDER by ID ASC ensures the graph plots the timeline correctly.
    cursor.execute('SELECT language, topic, vocab_json, score FROM sessions ORDER BY id ASC')
    results = cursor.fetchall()
    conn.close()
    return results