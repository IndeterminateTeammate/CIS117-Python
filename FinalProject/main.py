"""
Author: Sean Fay
Date: 14 Dec 2026 
Final Project: A python application that uses the Gemini API to help users 
learn new vocabulary in a language of their choice. The application will generate vocabulary
words, provide examples, and create a quiz to test the user's understanding.

Main.py Purpose: Entry point for the 'Words with Gemmy' application.
                 This file imports the Window class from gui_interface and launches
                 the application by instantiating it.
"""

from gui_interface import Window

if __name__ == '__main__':
    # Begins the program with the Window class, which builds the GUI and starts the mainloop.
    main_window = Window()