"""
Author: Sean Fay
Date: 14 Dec 2026 
Final Project: A python application that uses the Gemini API to help users 
learn new vocabulary in a language of their choice. The application will generate vocabulary
words, provide examples, and create a quiz to test the user's understanding.


gui_interface.py Purpose: 
Builds the CustomTkinter graphical user interface for the Vocabulary Quest 
("Words with Gemmy") application. Includes a welcome/home page, a nested language/topic 
selection menu, a vocabulary display page, an interactive radio-button quiz page,
and a tabbed history page with a matplotlib progress graph.

Class Foundation: The foundational Window class and mainloop structure
were adapted from the Week 14 GUI lesson.

AI Assistance: AI assisted in redesigning the basic Tkinter interface into
a modern CustomTkinter app. Specifically, AI assisted in:
1. Building the custom UserAssist class for hover tooltips.
2. Creating the "Wizard" style nested menu layout (language -> topic ->
   generate).
3. Writing the matplotlib graph logic to group database results by
   language, assign distinct line colors, and generate a dynamic legend.
4. Adding the mouse-wheel scrolling binding for the quiz frame. (though i still cant seem
   to make it work)
"""

import customtkinter as ctk
from tkinter import messagebox
import gemini_api
import database
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Global flag that controls whether User Assist popups are shown.
SHOW_ASSIST = True

# Mapping of language names to flag emoji characters.
FLAGS = {
    "Spanish": "🇪🇸",
    "French": "🇫🇷",
    "German": "🇩🇪",
    "Japanese": "🇯🇵",
    "Italian": "🇮🇹"
}


class UserAssist:
    
    """Creates a small popup window that appears when the mouse hovers over
    a widget, displaying a short help description."""

    def __init__(self, widget, text):
        
        """Initializes the UserAssist for a specific widget."""
        
        self.widget = widget
        self.text = text
        self.assist_window = None
        self.widget.bind("<Enter>", self.show_assist)
        self.widget.bind("<Leave>", self.hide_assist)

    def show_assist(self, event=None):
        
        """Displays the assist popup window offset from the widget."""

        if not SHOW_ASSIST:
            return
        x, y, _, _ = self.widget.bbox("insert")
        x += self.widget.winfo_rootx() + 60
        y += self.widget.winfo_rooty() + 80

        self.assist_window = ctk.CTkToplevel(self.widget)
        self.assist_window.wm_overrideredirect(True)
        self.assist_window.wm_geometry(f"+{x}+{y}")

        label = ctk.CTkLabel(self.assist_window, text=self.text,
                             fg_color="#2b2b2b", text_color="white",
                             corner_radius=8, padx=12, pady=8,
                             font=("Arial", 12))
        label.pack()

    def hide_assist(self, event=None):
        
        """Destroys the assist popup window when the mouse leaves the widget."""
        
        if self.assist_window:
            self.assist_window.destroy()
            self.assist_window = None


class Window:
    
    """Main application window class. Manages the CustomTkinter root window,
    page navigation, shared state (current vocabulary, current quiz, user
    answers), and the top navigation bar."""

    def __init__(self):
    
        """Initializes the database, configures the CustomTkinter theme, builds
        the root window and container frame, and displays the home page."""

        
        database.init_db()

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("green")

        self.window = ctk.CTk()
        self.window.title("Words with Gemmy")
        self.window.geometry("1000x750")

        # Shared state variables.
        self.current_vocab = []
        self.current_quiz = []
        self.user_answers = {}
        self.current_lang = ""

        # Main container frame that holds whichever page is currently shown.
        self.container = ctk.CTkFrame(self.window, fg_color="transparent")
        self.container.pack(fill="both", expand=True)

        self.show_home_page()
        self.window.mainloop()

    
    # Navigational Aids
    def clear_container(self):
        
        """Destroys all widgets in the container frame and removes any global
        mouse-wheel bindings so that page transitions do not leave stale
        event handlers attached to the window."""

        self.window.unbind_all("<MouseWheel>")
        self.window.unbind_all("<Button-4>")
        self.window.unbind_all("<Button-5>")
        for widget in self.container.winfo_children():
            widget.destroy()

    def create_top_nav(self, title_text, show_flag=False):
        
        """Builds the top navigation bar shown on every page."""

        nav_frame = ctk.CTkFrame(self.container, height=60, corner_radius=0)
        nav_frame.pack(fill="x", side="top")

        display_title = title_text
        if show_flag and self.current_lang in FLAGS:
            display_title = f"{FLAGS[self.current_lang]} {title_text}"

        title = ctk.CTkLabel(nav_frame, text=display_title, font=("Arial", 24, "bold"))
        title.pack(side="left", padx=20, pady=10)

        # Toggle switch for User Assist popups.
        self.assist_switch_var = ctk.BooleanVar(value=SHOW_ASSIST)
        switch = ctk.CTkSwitch(nav_frame, text="User Assist",
                               variable=self.assist_switch_var,
                               command=self.toggle_assist)
        switch.pack(side="right", padx=20)

        # Home button returns the user to the welcome page.
        home_btn = ctk.CTkButton(nav_frame, text="🏠 Home", width=100,
                                 command=self.show_home_page)
        home_btn.pack(side="right", padx=10, pady=10)

    def toggle_assist(self):
        
        """Updates the global SHOW_ASSIST flag based on the top-bar switch."""
        
        global SHOW_ASSIST
        SHOW_ASSIST = self.assist_switch_var.get()

    
    # Home Page
    def show_home_page(self):
        
        """Displays the welcome page with the application description and
        buttons for starting a study session or viewing progress history."""

        self.clear_container()
        self.create_top_nav("Words with Gemmy")

        welcome_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        welcome_frame.pack(pady=40, padx=40, fill="both", expand=True)

        title = ctk.CTkLabel(welcome_frame, text="Welcome to Words with Gemmy! 🦉",
                             font=("Arial", 32, "bold"), text_color="#2fa572")
        title.pack(pady=(20, 10))

        desc = ctk.CTkLabel(
            welcome_frame,
            text="This simple program allows you to learn basic words in a few different languages within\n"
                 "popular sociological domains. You can take the quiz as many times as you like\n"
                 "and review your history to see improvement.",
            font=("Arial", 16), justify="center"
        )
        desc.pack(pady=20)

        start_btn = ctk.CTkButton(welcome_frame, text="Start Learning!",
                                  font=("Arial", 20, "bold"), height=60,
                                  width=250, command=self.show_learn_page)
        start_btn.pack(pady=30)
        UserAssist(start_btn, "Choose a language and topic to begin.")

        hist_btn = ctk.CTkButton(welcome_frame, text="View My Progress",
                                 font=("Arial", 16), height=50, width=200,
                                 fg_color="gray", hover_color="gray30",
                                 command=self.show_history_page)
        hist_btn.pack(pady=10)
        UserAssist(hist_btn, "Review past scores and see a graph.")

    # Nested Dropdown Learning Selection Menu
    def show_learn_page(self):
        
        """Displays the nested selection menu. Initially only the language
        dropdown is visible; the topic dropdown and generate button are
        revealed progressively as the user makes selections."""
    
        self.clear_container()
        self.create_top_nav("Learn Vocabulary")

        self.menu_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self.menu_frame.pack(pady=50, expand=True)

        # Step 1: Language selection.
        step_label = ctk.CTkLabel(self.menu_frame, text="Step 1: Select your Language",
                                  font=("Arial", 18, "bold"))
        step_label.pack(pady=10)

        lang_options = [f"{FLAGS[k]} {k}" for k in FLAGS.keys()]

        self.lang_var = ctk.StringVar(value="")
        lang_menu = ctk.CTkOptionMenu(self.menu_frame, values=lang_options,
                                      variable=self.lang_var,
                                      command=self.lang_selected, width=250)
        lang_menu.pack(pady=10)

        # Step 2: Topic selection (hidden until language is chosen).
        self.topic_label = ctk.CTkLabel(self.menu_frame, text="Step 2: Select your Topic",
                                        font=("Arial", 18, "bold"))
        self.topic_var = ctk.StringVar(value="")
        self.topic_menu = ctk.CTkOptionMenu(self.menu_frame,
                                            values=["Food", "Travel", "School", "Everyday Conversations"],
                                            variable=self.topic_var,
                                            command=self.topic_selected, width=250)

        # Step 3: Generate button (hidden until topic is chosen).
        self.generate_btn = ctk.CTkButton(self.menu_frame, text="Generate Words",
                                          font=("Arial", 18, "bold"), height=50,
                                          command=self.generate_words)
        UserAssist(self.generate_btn, "Use Gemini to fetch vocabulary for your choices.")

    def lang_selected(self, choice):
        
        """Callback fired when the user selects a language. Stores the language
        name (stripping the flag emoji) and reveals the topic dropdown."""

    
        self.current_lang = choice.split(" ")[1]
        self.topic_label.pack(pady=(30, 10))
        self.topic_menu.pack(pady=10)

    def topic_selected(self, choice):
        
        """Callback fired when the user selects a topic. Reveals the Generate
        Words button."""

        self.generate_btn.pack(pady=40)

    # Vocabulary Display Page
    def generate_words(self):
        
        """Calls the Gemini API to fetch 10 vocabulary words for the selected
        language and topic, then displays each word along with its
        translation, example sentence, and sentence translation.

        On failure, displays an error message and a Try Again button.
        On success, displays a Take Quiz button."""

        lang = self.current_lang
        topic = self.topic_var.get()

        self.clear_container()
        self.create_top_nav(f"{topic} Vocabulary", show_flag=True)

        loading_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        loading_frame.pack(fill="both", expand=True, padx=40, pady=20)

        self.output_text = ctk.CTkTextbox(loading_frame, wrap="word", font=("Arial", 15))
        self.output_text.pack(fill="both", expand=True)

        self.output_text.insert("end", f"Generating vocabulary for {lang} ({topic})...\nPlease wait...")
        self.window.update()

        self.current_vocab = gemini_api.get_vocabulary(lang, topic)

        # Handle API failure with a retry option.
        if not self.current_vocab:
            self.output_text.delete("1.0", "end")
            self.output_text.insert("end", "Failed to get vocabulary. Check terminal for the raw Gemini response.")
            retry_btn = ctk.CTkButton(loading_frame, text="Try Again",
                                      fg_color="red", hover_color="darkred",
                                      command=self.generate_words)
            retry_btn.pack(pady=10)
            return

        # Display each vocabulary entry.
        self.output_text.delete("1.0", "end")
        for item in self.current_vocab:
            self.output_text.insert("end", f"Word: {item['word']}\n")
            self.output_text.insert("end", f"Translation: {item['translation']}\n")
            self.output_text.insert("end", f"Sentence: {item['sentence']}\n")
            self.output_text.insert("end", f"Translation: {item['sentence_translation']}\n")
            self.output_text.insert("end", "-------------------\n")

        self.quiz_btn = ctk.CTkButton(loading_frame, text="Take Quiz!",
                                      font=("Arial", 18, "bold"), height=50,
                                      width=200, command=self.show_quiz_page)
        self.quiz_btn.pack(pady=20)
        UserAssist(self.quiz_btn, "Test your knowledge on these words!")

    # Quiz Page
    def show_quiz_page(self):
        
        """Calls Gemini to generate a 5-question quiz based on the current
        vocabulary list, then builds an interactive quiz UI with radio
        buttons inside a scrollable frame."""
       
        if not self.current_vocab:
            messagebox.showwarning("Warning", "Please generate vocabulary first!")
            return

        self.clear_container()
        self.create_top_nav("Quiz Time!", show_flag=True)

        loading_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        loading_frame.pack(fill="both", expand=True, padx=20, pady=10)

        loading_label = ctk.CTkLabel(loading_frame, text="Generating Quiz...\nPlease wait.",
                                     font=("Arial", 16))
        loading_label.pack(pady=50)
        self.window.update()

        self.current_quiz = gemini_api.get_quiz(self.current_lang, self.current_vocab)

        for widget in loading_frame.winfo_children():
            widget.destroy()

        if not self.current_quiz:
            ctk.CTkLabel(loading_frame, text="Failed to generate quiz.").pack()
            return

        # Scrollable frame holds all questions and radio buttons.
        scroll_frame = ctk.CTkScrollableFrame(loading_frame, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True)

        # Bind mouse-wheel scrolling so it works anywhere over the frame.
        def _on_mousewheel(event):
            if event.num == 4 or event.delta > 0:
                scroll_frame._parent_canvas.yview_scroll(-1, "units")
            elif event.num == 5 or event.delta < 0:
                scroll_frame._parent_canvas.yview_scroll(1, "units")

        scroll_frame.bind_all("<MouseWheel>", _on_mousewheel)
        scroll_frame.bind_all("<Button-4>", _on_mousewheel)
        scroll_frame.bind_all("<Button-5>", _on_mousewheel)

        # Build one question block per quiz question.
        self.user_answers = {}
        for i, q in enumerate(self.current_quiz):
            q_label = ctk.CTkLabel(scroll_frame, text=f"{i+1}. {q['question']}",
                                   font=("Arial", 16, "bold"),
                                   wraplength=800, justify="left")
            q_label.pack(anchor="w", pady=(15, 5))

            # StringVar stores the selected letter (A/B/C/D) for this question.
            self.user_answers[i] = ctk.StringVar(value="")
            for j, opt in enumerate(q['options']):
                letter = chr(65 + j)
                # Avoid double letters if Gemini included "A) " in the option text.
                clean_opt = opt[3:] if opt.startswith(f"{letter})") else opt
                rb = ctk.CTkRadioButton(scroll_frame,
                                        text=f"{letter}) {clean_opt}",
                                        variable=self.user_answers[i],
                                        value=letter, font=("Arial", 14))
                rb.pack(anchor="w", padx=20, pady=2)

        submit_btn = ctk.CTkButton(loading_frame, text="Submit Answers",
                                   font=("Arial", 16, "bold"), height=50,
                                   command=self.submit_quiz)
        submit_btn.pack(pady=10)
        UserAssist(submit_btn, "Calculate your score and save it.")

    def submit_quiz(self):
        
        """Grades the quiz by comparing each user_answers StringVar to the
        correct answer in current_quiz. Saves the session to the database,
        then displays a results page with per-question feedback and the
        final score.

        Resets current_vocab afterward so the user must generate new words
        before taking another quiz.
        """
        score = 0
        results_text = "--- QUIZ RESULTS ---\n\n"

        for i, q in enumerate(self.current_quiz):
            user_choice = self.user_answers[i].get()
            correct_answer = q['answer']

            if user_choice == correct_answer:
                score += 1
                results_text += f"Q{i+1}: Correct!\n"
            else:
                results_text += f"Q{i+1}: Incorrect. You chose {user_choice}, correct was {correct_answer}.\n"

        results_text += f"\nFinal Score: {score} / {len(self.current_quiz)}\n"

        # Save the session to SQLite database.
        database.save_session(self.current_lang, self.topic_var.get(),
                              self.current_vocab, score)
        results_text += "\n(Results saved to Database)"

        # Show the results page.
        self.clear_container()
        self.create_top_nav("Quiz Results", show_flag=True)

        result_label = ctk.CTkLabel(self.container,
                                    text=f"You scored {score} / {len(self.current_quiz)}!",
                                    font=("Arial", 28, "bold"), text_color="#2fa572")
        result_label.pack(pady=20)

        textbox = ctk.CTkTextbox(self.container, wrap="word",
                                 font=("Arial", 14), height=250)
        textbox.pack(fill="both", expand=True, padx=40, pady=10)
        textbox.insert("end", results_text)

        home_btn = ctk.CTkButton(self.container, text="Back to Home",
                                 font=("Arial", 16), command=self.show_home_page)
        home_btn.pack(pady=20)

        # Clear vocabulary so a new quiz requires fresh vocabulary.
        self.current_vocab = []

    # History and Graph
    def show_history_page(self):
        
        """Displays a tabbed view with two tabs: one for the matplotlib
        progress graph and one for the raw text history. Both tabs are
        populated by load_history_and_graph()."""

        self.clear_container()
        self.create_top_nav("My Progress")

        # Tabview separates the graph and the text history.
        self.tabview = ctk.CTkTabview(self.container, width=900, height=600)
        self.tabview.pack(padx=20, pady=20, fill="both", expand=True)

        self.tabview.add("📈 Progress Graph")
        self.tabview.add("📜 History Text")

        # Graph tab.
        self.graph_frame = ctk.CTkFrame(self.tabview.tab("📈 Progress Graph"),
                                        fg_color="transparent")
        self.graph_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Vocab/Quiz history tab.
        self.history_text = ctk.CTkTextbox(self.tabview.tab("📜 History Text"),
                                           font=("Arial", 14))
        self.history_text.pack(fill="both", expand=True, padx=10, pady=10)

        self.load_history_and_graph()

    def load_history_and_graph(self):
        
        """Retrieves all saved sessions from the database, fills the text
        history tab, and builds a matplotlib line graph with one line per
        language.

        Data is grouped by language so each language gets its own colored
        line and legend entry. The x-axis is the attempt number for that
        specific language, and the y-axis is the score out of 5."""

        history = database.get_history()

        if not history:
            self.history_text.insert("end", "No saved history found.\nTake a quiz first!")
            return

        self.history_text.insert("end", "--- SAVED HISTORY ---\n\n")

        # Group data by language for plotting:
        language_data = {}

        # Distinct colors assigned to languages in order of first appearance.
        colors = ['#2fa572', '#3a86ff', '#ff006e', '#fb5607', '#8338ec']
        color_index = 0

        for row in history:
            lang, topic, vocab_str, score = row

            # Populate the text history tab.
            self.history_text.insert("end", f"Language: {lang} | Topic: {topic} | Score: {score}/5\n")
            self.history_text.insert("end", f"Words: {vocab_str}\n")
            self.history_text.insert("end", "-------------------\n")

            # Prepare data for the graph.
            if lang not in language_data:
                language_data[lang] = {
                    "x": [],
                    "y": [],
                    "color": colors[color_index % len(colors)]
                }
                color_index += 1

            # X axis is the attempt number for that specific language (1, 2, 3...).
            attempt_num = len(language_data[lang]["x"]) + 1
            language_data[lang]["x"].append(attempt_num)
            language_data[lang]["y"].append(score)

        # Generate The Graph
        fig, ax = plt.subplots(figsize=(7, 5), dpi=100)
        fig.patch.set_facecolor('#ebebeb')
        ax.set_facecolor('#ebebeb')

        # Plot a separate line for each language.
        for lang, data in language_data.items():
            ax.plot(data["x"], data["y"], marker='o', linewidth=3,
                    color=data["color"], label=lang)

            # Add score labels next to each data point.
            for i, score in enumerate(data["y"]):
                ax.text(data["x"][i], score + 0.15, str(score),
                        ha='center', va='bottom',
                        fontweight='bold', color=data["color"])

        # Format the graph.
        ax.set_title("Quiz Scores Over Time by Language", fontsize=14, fontweight='bold')
        ax.set_xlabel("Attempt Number", fontsize=11)
        ax.set_ylabel("Score (out of 5)", fontsize=11)
        ax.set_ylim(0, 5.5)
        ax.set_xticks(range(1, max([max(d["x"]) for d in language_data.values()]) + 1))

        # Add the legend (the key) outside the plot area.
        ax.legend(title="Languages", loc="upper left", bbox_to_anchor=(1.05, 1))
        fig.tight_layout()

        # Embed the matplotlib figure into the Tkinter graph frame.
        canvas = FigureCanvasTkAgg(fig, master=self.graph_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=5, pady=5)


if __name__ == "__main__":
    main_window = Window()