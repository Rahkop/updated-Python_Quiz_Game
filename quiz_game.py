import tkinter as tk
from tkinter import messagebox
import requests
import random
import html
import sqlite3


class QuizApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Quiz App")
        self.root.geometry("600x450")
        self.root.config(bg="#E6F0FA")

        # Database setup
        self.conn = sqlite3.connect("quiz.db")
        self.cursor = self.conn.cursor()
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT,
                score INTEGER
            )
        """)
        self.conn.commit()

        # Default username
        self.username = "Player1"
        self.questions = []
        self.score = 0
        self.current_question = 0

        # Start fetching quiz
        self.load_questions()

    # ---------------------- Fetch Questions from API ----------------------

    def load_questions(self):
        try:
            url = "https://opentdb.com/api.php?amount=10&category=18&type=multiple"  # Category 18 = Science: Computers
            response = requests.get(url)
            data = response.json()

            for item in data["results"]:
                question = html.unescape(item["question"])
                correct_answer = html.unescape(item["correct_answer"])
                options = [html.unescape(opt) for opt in item["incorrect_answers"]]
                options.append(correct_answer)
                random.shuffle(options)

                # Filter for Python-related questions only
                if "python" in question.lower():
                    self.questions.append({
                        "question": question,
                        "options": options,
                        "answer": correct_answer
                    })

            # If not enough Python-specific questions found, add some default ones
            if len(self.questions) < 5:
                self.questions.extend(self.default_python_questions())

            random.shuffle(self.questions)
            self.display_question()

        except Exception as e:
            messagebox.showerror("Error", f"Failed to fetch quiz questions.\n{e}")
            self.questions = self.default_python_questions()
            self.display_question()

    # ---------------------- Default Fallback Questions ----------------------

    def default_python_questions(self):
        return [
            {"question": "What is the output of print(2 ** 3)?", "options": ["6", "8", "9", "5"], "answer": "8"},
            {"question": "Which of these is used to define a function?", "options": ["def", "func", "define", "method"], "answer": "def"},
            {"question": "What data type is the result of 3 / 2 in Python 3?", "options": ["int", "float", "double", "long"], "answer": "float"},
            {"question": "Which of these creates a list?", "options": ["{}", "[]", "()", "<>"], "answer": "[]"},
            {"question": "What keyword is used to handle exceptions?", "options": ["try", "except", "catch", "handle"], "answer": "except"}
        ]

    # ---------------------- Display GUI ----------------------

    def display_question(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        if self.current_question >= len(self.questions):
            self.show_result()
            return

        q_data = self.questions[self.current_question]
        tk.Label(self.root, text="🧠 Python Quiz 🧠", font=("Helvetica", 18, "bold"), bg="#E6F0FA").pack(pady=10)
        tk.Label(self.root, text=q_data["question"], font=("Helvetica", 14), bg="#E6F0FA", wraplength=500).pack(pady=20)

        self.var = tk.StringVar(value="")
        for opt in q_data["options"]:
            tk.Radiobutton(
                self.root, text=opt, variable=self.var, value=opt,
                font=("Helvetica", 12), bg="#E6F0FA", anchor="w"
            ).pack(fill="x", padx=40, pady=5)

        tk.Button(self.root, text="Next", command=self.next_question,
                  bg="#0078D7", fg="white", font=("Helvetica", 12, "bold")).pack(pady=20)

    # ---------------------- Quiz Flow ----------------------

    def next_question(self):
        selected = self.var.get()
        if selected == "":
            messagebox.showwarning("Warning", "Please select an answer!")
            return

        if selected == self.questions[self.current_question]["answer"]:
            self.score += 1

        self.current_question += 1
        self.display_question()

    # ---------------------- Save and Show Results ----------------------

    def save_score(self):
        self.cursor.execute("INSERT INTO scores (username, score) VALUES (?, ?)", (self.username, self.score))
        self.conn.commit()

    def show_result(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        result_text = f"🎉 Quiz Completed!\n\nYour Score: {self.score}/{len(self.questions)}"
        tk.Label(self.root, text=result_text, font=("Helvetica", 16, "bold"), bg="#E6F0FA").pack(pady=30)

        self.save_score()

        tk.Button(self.root, text="View Leaderboard", command=self.show_leaderboard,
                  bg="#FFD700", font=("Helvetica", 12, "bold")).pack(pady=10)
        tk.Button(self.root, text="Exit", command=self.root.destroy,
                  bg="#DC143C", fg="white", font=("Helvetica", 12, "bold")).pack(pady=10)

    # ---------------------- Leaderboard ----------------------

    def show_leaderboard(self):
        self.cursor.execute("SELECT username, score FROM scores ORDER BY score DESC LIMIT 5")
        rows = self.cursor.fetchall()

        leaderboard = tk.Toplevel(self.root)
        leaderboard.title("Leaderboard")
        leaderboard.config(bg="#FFF8DC")

        tk.Label(leaderboard, text="🏆 Top 5 Scores 🏆",
                 font=("Helvetica", 16, "bold"), bg="#FFF8DC").pack(pady=10)

        for i, (user, sc) in enumerate(rows, start=1):
            tk.Label(leaderboard, text=f"{i}. {user} — {sc} pts",
                     font=("Helvetica", 12), bg="#FFF8DC").pack()


# ------------------------- Run App -------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = QuizApp(root)
    root.mainloop()

