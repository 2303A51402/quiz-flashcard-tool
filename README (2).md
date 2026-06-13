# 📚 Quiz & Flashcard Study Tool

An interactive **desktop application** built with Python's Tkinter, designed to help students study smarter through timed quizzes and spaced-repetition flashcards.

## ✨ Features

- 🎯 **Multiple Subjects** — Python, Java, and DBMS question banks (easily extendable)
- ⏱ **Timed Quizzes** — 30-second timer per question with live scoring
- 🃏 **Flashcard Mode** — Uses a simple **spaced-repetition algorithm**: cards you get wrong appear more frequently, helping you focus on weak areas
- 📝 **Wrong-Answer Review** — After each quiz, review exactly which questions you got wrong and what the correct answers were
- 🏆 **Leaderboard** — Top 10 quiz scores saved persistently across sessions
- 💾 **Persistent Storage** — Flashcard performance and leaderboard data saved using JSON

## 🛠️ Tech Stack

- **Language:** Python 3
- **GUI Framework:** Tkinter (built-in, no extra installs needed)
- **Storage:** JSON (file-based)
- **Concepts used:** GUI event-driven programming, algorithms (weighted spaced repetition), file I/O, OOP (class-based design)

## 🚀 How to Run

1. Make sure Python 3 is installed (Tkinter comes built-in with Python on most systems).
2. Clone this repository:
   ```bash
   git clone https://github.com/2303A51402/quiz-flashcard-tool.git
   cd quiz-flashcard-tool
   ```
3. Run the application:
   ```bash
   python quiz_app.py
   ```
4. A desktop window will open — choose a subject to start a quiz, or try Flashcard Mode!

## 🧠 How Spaced Repetition Works Here

Each flashcard tracks how many times you marked it "Didn't know." When building your flashcard deck:
- Cards you struggled with appear **more often** in the shuffled deck
- Cards you know well appear **less often**

This mirrors real spaced-repetition study techniques used in apps like Anki.

## 📁 Project Structure

```
quiz-flashcard-tool/
├── quiz_app.py        # Main application
├── quiz_data.json     # Auto-created: flashcard performance stats
├── leaderboard.json   # Auto-created: top quiz scores
└── README.md
```

## 🔮 Future Improvements

- Add more subjects and a larger question bank
- Allow users to add their own custom questions via the UI
- Add difficulty levels (Easy / Medium / Hard)
- Export performance reports

## 👤 Author

**Vanga Kalyan Prasad**
Final-Year B.Tech CSE Student
[LinkedIn](https://linkedin.com/in/kalyan-p-0135a53b6) · [Portfolio](https://2303a51402.github.io/kalyanprasad.github.io/)
