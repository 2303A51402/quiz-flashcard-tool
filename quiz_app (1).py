"""
Quiz & Flashcard Study Tool (GUI Edition)
-------------------------------------------
An interactive desktop application built with Tkinter that helps
students study through timed quizzes and spaced-repetition flashcards.

Features:
- Multiple subjects with question banks
- Timed quizzes with live scoring
- Flashcard mode with simple spaced-repetition (wrong cards repeat sooner)
- Wrong-answer review mode
- Leaderboard with persistent JSON storage

Author: Vanga Kalyan Prasad
"""

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import random
import time

DATA_FILE = "quiz_data.json"
LEADERBOARD_FILE = "leaderboard.json"

# ---------------------------------------------------------------------
# Color palette
# ---------------------------------------------------------------------
COLOR_BG = "#1e3a5f"        # deep navy background
COLOR_CARD = "#ffffff"      # white cards
COLOR_ACCENT = "#f4b942"    # warm gold accent
COLOR_PRIMARY = "#2e6fb5"   # blue buttons
COLOR_SUCCESS = "#3aa655"   # green
COLOR_DANGER = "#e0524d"    # red
COLOR_TEXT_LIGHT = "#eaf2fb"
COLOR_TEXT_DARK = "#1e3a5f"
COLOR_MUTED = "#9bb6d4"

# ---------------------------------------------------------------------
# Sample question bank — each subject has a list of (question, options, answer_index)
# ---------------------------------------------------------------------
QUESTION_BANK = {
    "Python": [
        ("Which keyword is used to define a function in Python?",
         ["func", "def", "function", "lambda"], 1),
        ("What is the output of len('Hello')?",
         ["4", "5", "6", "Error"], 1),
        ("Which data type is mutable in Python?",
         ["Tuple", "String", "List", "Int"], 2),
        ("Which symbol is used for comments in Python?",
         ["//", "#", "/* */", "--"], 1),
        ("What does 'OOP' stand for?",
         ["Object Oriented Programming", "Open Operating Protocol",
          "Order Of Precedence", "Output Operation Process"], 0),
    ],
    "Java": [
        ("Which keyword is used to inherit a class in Java?",
         ["implements", "extends", "inherits", "super"], 1),
        ("What is the default value of a boolean in Java?",
         ["true", "false", "0", "null"], 1),
        ("Which method is the entry point of a Java program?",
         ["start()", "run()", "main()", "init()"], 2),
        ("Java is platform ______.",
         ["dependent", "independent", "specific", "restricted"], 1),
        ("Which collection does not allow duplicate elements?",
         ["ArrayList", "LinkedList", "Set", "Stack"], 2),
    ],
    "DBMS": [
        ("Which SQL command is used to remove a table?",
         ["DELETE", "DROP", "REMOVE", "TRUNCATE"], 1),
        ("A primary key cannot contain ______ values.",
         ["duplicate", "null", "both duplicate and null", "any"], 2),
        ("Which normal form removes transitive dependency?",
         ["1NF", "2NF", "3NF", "BCNF"], 2),
        ("JOIN is used to combine rows from ______ tables.",
         ["one", "two or more", "only three", "no"], 1),
        ("Which command is used to fetch data from a database?",
         ["GET", "FETCH", "SELECT", "SHOW"], 2),
    ],
}


# ---------------------------------------------------------------------
# Data persistence helpers
# ---------------------------------------------------------------------
def load_json(path, default):
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return default


def save_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=4)


# ---------------------------------------------------------------------
# Main Application
# ---------------------------------------------------------------------
class QuizApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Quiz & Flashcard Study Tool")
        self.geometry("560x460")
        self.resizable(False, False)
        self.configure(bg="#1e3a5f")

        # Persistent data
        self.flashcard_stats = load_json(DATA_FILE, {})
        self.leaderboard = load_json(LEADERBOARD_FILE, [])

        # Quiz session state
        self.current_subject = None
        self.questions = []
        self.q_index = 0
        self.score = 0
        self.wrong_answers = []
        self.timer_seconds = 0
        self.timer_running = False

        self.show_home()

    # ------------------------------------------------------------
    # Helper to clear the window
    # ------------------------------------------------------------
    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()

    # ------------------------------------------------------------
    # HOME SCREEN
    # ------------------------------------------------------------
    def show_home(self):
        self.clear()
        self.configure(bg=COLOR_BG)
        tk.Label(self, text="📚 Quiz & Flashcard Study Tool",
                 font=("Helvetica", 20, "bold"), bg=COLOR_BG, fg=COLOR_TEXT_LIGHT).pack(pady=25)

        tk.Label(self, text="Select a Subject", font=("Helvetica", 12, "bold"),
                 bg=COLOR_BG, fg=COLOR_ACCENT).pack(pady=5)

        subject_colors = [COLOR_PRIMARY, "#3f7fc6", "#5a93d6"]
        for i, subject in enumerate(QUESTION_BANK):
            tk.Button(self, text=subject, font=("Helvetica", 12, "bold"), width=22,
                      bg=subject_colors[i % len(subject_colors)], fg="white",
                      relief="flat", bd=0, cursor="hand2", activebackground=COLOR_ACCENT,
                      command=lambda s=subject: self.start_quiz(s)).pack(pady=6)

        tk.Label(self, text="", bg=COLOR_BG).pack(pady=4)

        tk.Button(self, text="🃏 Flashcard Mode", font=("Helvetica", 12, "bold"), width=22,
                  bg=COLOR_ACCENT, fg=COLOR_TEXT_DARK, relief="flat", bd=0, cursor="hand2",
                  command=self.show_flashcard_subjects).pack(pady=6)

        tk.Button(self, text="🏆 Leaderboard", font=("Helvetica", 12, "bold"), width=22,
                  bg="#27496d", fg=COLOR_TEXT_LIGHT, relief="flat", bd=0, cursor="hand2",
                  command=self.show_leaderboard).pack(pady=6)

    # ------------------------------------------------------------
    # QUIZ MODE
    # ------------------------------------------------------------
    def start_quiz(self, subject):
        self.current_subject = subject
        self.questions = QUESTION_BANK[subject][:]
        random.shuffle(self.questions)
        self.q_index = 0
        self.score = 0
        self.wrong_answers = []
        self.timer_seconds = 30
        self.timer_running = True
        self.show_question()
        self.update_timer()

    def update_timer(self):
        if not self.timer_running:
            return
        if self.timer_seconds <= 0:
            self.timer_running = False
            self.next_question(timeout=True)
            return
        if hasattr(self, "timer_label"):
            self.timer_label.config(text=f"⏱ {self.timer_seconds}s")
        self.timer_seconds -= 1
        self.after(1000, self.update_timer)

    def show_question(self):
        self.clear()
        self.configure(bg=COLOR_BG)
        if self.q_index >= len(self.questions):
            self.show_results()
            return

        question, options, correct_idx = self.questions[self.q_index]

        top = tk.Frame(self, bg=COLOR_BG)
        top.pack(fill="x", pady=10, padx=20)
        tk.Label(top, text=f"{self.current_subject} — Q{self.q_index+1}/{len(self.questions)}",
                 font=("Helvetica", 11, "bold"), bg=COLOR_BG, fg=COLOR_MUTED).pack(side="left")
        self.timer_label = tk.Label(top, text=f"⏱ {self.timer_seconds}s",
                                     font=("Helvetica", 11, "bold"), bg=COLOR_BG, fg=COLOR_ACCENT)
        self.timer_label.pack(side="right")

        tk.Label(self, text=question, font=("Helvetica", 13, "bold"), wraplength=480,
                 justify="left", bg=COLOR_BG, fg=COLOR_TEXT_LIGHT).pack(pady=20, padx=20)

        option_colors = ["#2e6fb5", "#3f7fc6", "#5a93d6", "#27496d"]
        for i, opt in enumerate(options):
            tk.Button(self, text=opt, font=("Helvetica", 11, "bold"), width=42, anchor="w",
                      bg=COLOR_CARD, fg=COLOR_TEXT_DARK, relief="flat", bd=0, cursor="hand2",
                      activebackground=COLOR_ACCENT,
                      command=lambda i=i, c=correct_idx: self.answer_question(i, c)).pack(pady=5, padx=20)

        tk.Label(self, text=f"Score: {self.score}", font=("Helvetica", 10, "bold"),
                 bg=COLOR_BG, fg=COLOR_ACCENT).pack(pady=15)

    def answer_question(self, selected, correct):
        self.timer_running = False
        question, options, correct_idx = self.questions[self.q_index]
        if selected == correct:
            self.score += 1
        else:
            self.wrong_answers.append({
                "question": question,
                "your_answer": options[selected],
                "correct_answer": options[correct]
            })
        self.next_question()

    def next_question(self, timeout=False):
        if timeout:
            question, options, correct_idx = self.questions[self.q_index]
            self.wrong_answers.append({
                "question": question,
                "your_answer": "(no answer - time out)",
                "correct_answer": options[correct_idx]
            })
        self.q_index += 1
        self.timer_seconds = 30
        self.timer_running = True
        self.show_question()
        if self.timer_running:
            self.update_timer()

    def show_results(self):
        self.clear()
        self.configure(bg=COLOR_BG)
        tk.Label(self, text="🎉 Quiz Completed!", font=("Helvetica", 20, "bold"),
                 bg=COLOR_BG, fg=COLOR_ACCENT).pack(pady=25)

        tk.Label(self, text=f"Your Score: {self.score} / {len(self.questions)}",
                 font=("Helvetica", 14, "bold"), bg=COLOR_BG, fg=COLOR_TEXT_LIGHT).pack(pady=10)

        # Save to leaderboard
        self.leaderboard.append({
            "subject": self.current_subject,
            "score": self.score,
            "total": len(self.questions)
        })
        self.leaderboard.sort(key=lambda x: x["score"], reverse=True)
        self.leaderboard = self.leaderboard[:10]
        save_json(LEADERBOARD_FILE, self.leaderboard)

        if self.wrong_answers:
            tk.Button(self, text="📝 Review Wrong Answers", font=("Helvetica", 11, "bold"), width=24,
                      bg=COLOR_DANGER, fg="white", relief="flat", bd=0, cursor="hand2",
                      command=self.show_review).pack(pady=8)

        tk.Button(self, text="🔄 Try Another Quiz", font=("Helvetica", 11, "bold"), width=24,
                  bg=COLOR_PRIMARY, fg="white", relief="flat", bd=0, cursor="hand2",
                  command=self.show_home).pack(pady=8)

    def show_review(self):
        self.clear()
        self.configure(bg=COLOR_BG)
        tk.Label(self, text="📝 Wrong Answer Review", font=("Helvetica", 16, "bold"),
                 bg=COLOR_BG, fg=COLOR_ACCENT).pack(pady=15)

        canvas_frame = tk.Frame(self, bg=COLOR_BG)
        canvas_frame.pack(fill="both", expand=True, padx=20)

        for i, item in enumerate(self.wrong_answers, start=1):
            box = tk.Frame(canvas_frame, bg=COLOR_CARD, relief="flat", bd=0)
            box.pack(fill="x", pady=5)
            tk.Label(box, text=f"Q{i}: {item['question']}", font=("Helvetica", 10, "bold"),
                     bg=COLOR_CARD, wraplength=480, justify="left", fg=COLOR_TEXT_DARK).pack(anchor="w", padx=10, pady=(8, 3))
            tk.Label(box, text=f"Your answer: {item['your_answer']}", font=("Helvetica", 9, "bold"),
                     bg=COLOR_CARD, fg=COLOR_DANGER).pack(anchor="w", padx=10)
            tk.Label(box, text=f"Correct answer: {item['correct_answer']}", font=("Helvetica", 9, "bold"),
                     bg=COLOR_CARD, fg=COLOR_SUCCESS).pack(anchor="w", padx=10, pady=(0, 8))

        tk.Button(self, text="⬅ Back to Home", font=("Helvetica", 11, "bold"), width=20,
                  bg=COLOR_PRIMARY, fg="white", relief="flat", bd=0, cursor="hand2",
                  command=self.show_home).pack(pady=15)

    # ------------------------------------------------------------
    # FLASHCARD MODE (with simple spaced repetition)
    # ------------------------------------------------------------
    def show_flashcard_subjects(self):
        self.clear()
        self.configure(bg=COLOR_BG)
        tk.Label(self, text="🃏 Flashcard Mode — Choose a Subject", font=("Helvetica", 16, "bold"),
                 bg=COLOR_BG, fg=COLOR_ACCENT).pack(pady=25)

        for subject in QUESTION_BANK:
            tk.Button(self, text=subject, font=("Helvetica", 12, "bold"), width=22,
                      bg=COLOR_ACCENT, fg=COLOR_TEXT_DARK, relief="flat", bd=0, cursor="hand2",
                      command=lambda s=subject: self.start_flashcards(s)).pack(pady=6)

        tk.Button(self, text="⬅ Back to Home", font=("Helvetica", 11, "bold"), width=22,
                  bg="#27496d", fg=COLOR_TEXT_LIGHT, relief="flat", bd=0, cursor="hand2",
                  command=self.show_home).pack(pady=25)

    def start_flashcards(self, subject):
        self.current_subject = subject
        # Build a weighted deck: cards with higher "wrong count" appear more often
        deck = []
        for idx, q in enumerate(QUESTION_BANK[subject]):
            key = f"{subject}_{idx}"
            wrong_count = self.flashcard_stats.get(key, 0)
            weight = 1 + wrong_count * 2  # harder cards repeat more
            deck.extend([idx] * weight)
        random.shuffle(deck)

        self.fc_deck = deck
        self.fc_pos = 0
        self.fc_showing_answer = False
        self.show_flashcard()

    def show_flashcard(self):
        self.clear()
        self.configure(bg=COLOR_BG)
        if self.fc_pos >= len(self.fc_deck):
            tk.Label(self, text="✅ Flashcard session complete!", font=("Helvetica", 16, "bold"),
                     bg=COLOR_BG, fg=COLOR_ACCENT).pack(pady=40)
            tk.Button(self, text="⬅ Back to Home", font=("Helvetica", 11, "bold"), width=20,
                      bg=COLOR_PRIMARY, fg="white", relief="flat", bd=0, cursor="hand2",
                      command=self.show_home).pack(pady=10)
            return

        idx = self.fc_deck[self.fc_pos]
        question, options, correct_idx = QUESTION_BANK[self.current_subject][idx]
        answer = options[correct_idx]

        tk.Label(self, text=f"{self.current_subject} — Card {self.fc_pos+1}/{len(self.fc_deck)}",
                 font=("Helvetica", 11, "bold"), bg=COLOR_BG, fg=COLOR_MUTED).pack(pady=15)

        card = tk.Frame(self, bg=COLOR_CARD, relief="flat", bd=0, width=440, height=180,
                        highlightbackground=COLOR_ACCENT, highlightthickness=2)
        card.pack(pady=20)
        card.pack_propagate(False)

        if not self.fc_showing_answer:
            tk.Label(card, text=question, font=("Helvetica", 13, "bold"), wraplength=400,
                     justify="center", bg=COLOR_CARD, fg=COLOR_TEXT_DARK).pack(expand=True)
            tk.Button(self, text="Show Answer", font=("Helvetica", 11, "bold"), width=20,
                      bg=COLOR_ACCENT, fg=COLOR_TEXT_DARK, relief="flat", bd=0, cursor="hand2",
                      command=self.flip_card).pack(pady=10)
        else:
            tk.Label(card, text=answer, font=("Helvetica", 14, "bold"), wraplength=400,
                     justify="center", bg=COLOR_CARD, fg=COLOR_SUCCESS).pack(expand=True)

            btn_frame = tk.Frame(self, bg=COLOR_BG)
            btn_frame.pack(pady=10)
            tk.Button(btn_frame, text="✅ I knew it", font=("Helvetica", 11, "bold"), width=15,
                      bg=COLOR_SUCCESS, fg="white", relief="flat", bd=0, cursor="hand2",
                      command=lambda: self.rate_flashcard(idx, True)).pack(side="left", padx=5)
            tk.Button(btn_frame, text="❌ Didn't know", font=("Helvetica", 11, "bold"), width=15,
                      bg=COLOR_DANGER, fg="white", relief="flat", bd=0, cursor="hand2",
                      command=lambda: self.rate_flashcard(idx, False)).pack(side="left", padx=5)

    def flip_card(self):
        self.fc_showing_answer = True
        self.show_flashcard()

    def rate_flashcard(self, idx, knew_it):
        key = f"{self.current_subject}_{idx}"
        if knew_it:
            self.flashcard_stats[key] = max(0, self.flashcard_stats.get(key, 0) - 1)
        else:
            self.flashcard_stats[key] = self.flashcard_stats.get(key, 0) + 1
        save_json(DATA_FILE, self.flashcard_stats)

        self.fc_pos += 1
        self.fc_showing_answer = False
        self.show_flashcard()

    # ------------------------------------------------------------
    # LEADERBOARD
    # ------------------------------------------------------------
    def show_leaderboard(self):
        self.clear()
        self.configure(bg=COLOR_BG)
        tk.Label(self, text="🏆 Leaderboard — Top Scores", font=("Helvetica", 16, "bold"),
                 bg=COLOR_BG, fg=COLOR_ACCENT).pack(pady=25)

        if not self.leaderboard:
            tk.Label(self, text="No quiz attempts yet. Play a quiz to get on the board!",
                     font=("Helvetica", 11), bg=COLOR_BG, fg=COLOR_MUTED).pack(pady=20)
        else:
            for i, entry in enumerate(self.leaderboard, start=1):
                row = tk.Frame(self, bg=COLOR_CARD, relief="flat", bd=0)
                row.pack(fill="x", padx=40, pady=3)
                tk.Label(row, text=f"#{i}  {entry['subject']}", font=("Helvetica", 11, "bold"),
                         bg=COLOR_CARD, fg=COLOR_TEXT_DARK).pack(side="left", padx=10, pady=6)
                tk.Label(row, text=f"{entry['score']} / {entry['total']}", font=("Helvetica", 11, "bold"),
                         bg=COLOR_CARD, fg=COLOR_PRIMARY).pack(side="right", padx=10, pady=6)

        tk.Button(self, text="⬅ Back to Home", font=("Helvetica", 11, "bold"), width=20,
                  bg=COLOR_PRIMARY, fg="white", relief="flat", bd=0, cursor="hand2",
                  command=self.show_home).pack(pady=20)


if __name__ == "__main__":
    app = QuizApp()
    app.mainloop()
