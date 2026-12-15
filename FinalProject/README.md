# Words with Gemmy (Vocabulary Quest)

CIS117 — Introduction to Generative AI and API Programming — Final Project 
Author: Sean Fay  
Date: December 2026

## Video Demonstration @ google drive link below

🎥 https://drive.google.com/file/d/1pvfHrYvokBioZsiYNOFvXCwZ9qUG4G1E/view?usp=sharing

## Overview

**Words with Gemmy** is a Python application that uses the Google Gemini API to help
users learn basic vocabulary in a language of their choice. The user selects a
language and a topic, Gemini generates 10 vocabulary words with translations and
example sentences, and the app then generates a 5-question multiple-choice quiz
based on those words. Every quiz session is saved to a local SQLite database, and
the user can review their history and a matplotlib progress graph showing
improvement per language.

## Features

- **Nested language/topic menu** — language first, then topic, then generate
- **AI-generated vocabulary** — 10 words per session, each with:
  - the word in the target language
  - its English translation
  - an example sentence
  - the English translation of the sentence
- **AI-generated quiz** — 5 multiple-choice questions with clickable radio buttons
- **Score calculation in Python** — per-question feedback and final score
- **SQLite persistence** — saves language, topic, vocabulary, and score
- **Progress graph** — matplotlib line graph grouped by language, with legend
- **User Assist** — hover tooltips on buttons, with a toggle switch in the top bar
- **CustomTkinter GUI** — clean modern interface with a top navigation bar

## Project Structure

| File | Purpose |
|------|---------|
| `main.py` | Entry point — launches the application |
| `gui_interface.py` | CustomTkinter GUI — all pages, User Assist, graph rendering |
| `gemini_api.py` | All Gemini API communication and JSON parsing |
| `database.py` | SQLite table creation, auto-migration, save, and history retrieval |

## Setup & Running

> **Note:** The Gemini API key is intentionally not included in this repository
> for security reasons. You must add your own free API key before running.

### 1. Install dependencies

```powershell
pip install customtkinter google-genai matplotlib pillow
