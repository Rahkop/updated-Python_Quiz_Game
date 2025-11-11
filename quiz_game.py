import sqlite3
import tkinter as tk
import requests
import random

# --- Fetch Questions from API ---
def get_questions(amount=5):
    url = f"https://opentdb.com/api.php?amount={amount}&type=multiple"
    response = requests.get(url)
    data = response.json()
    return data["results"]

# --- Quiz Application Class ---
class QuizApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Quiz App")
        self.root.geometry("600x400")
        self.root.config(bg="#f2f2f2")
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
        self.questions = get_questions(5)
        self.q_index = 0
        self.score = 0

        self.title_label = tk.Label(root, text="Welcome to the Quiz!", font=("Helvetica", 18, "bold"), bg="#f2f2f2")
        self.title_label.pack(pady=20)

        self.question_label = tk.Label(root, text="", font=("Arial", 14), wraplength=500, bg="#f2f2f2")
        self.question_label.pack(pady=10)

        self.option_buttons = []
        for i in range(4):
            btn = tk.Button(root, text="", width=40, font=("Arial", 12), command=lambda i=i: self.check_answer(i))
            btn.pack(pady=5)
            self.option_buttons.append(btn)

        self.next_button = tk.Button(root, text="Next", state="disabled", command=self.next_question)
        self.next_button.pack(pady=20)

        self.display_question()

    def display_question(self):
        if self.q_index < len(self.questions):
            q = self.questions[self.q_index]
            question = q["question"]
            options = q["incorrect_answers"] + [q["correct_answer"]]
            random.shuffle(options)

            self.correct_answer = q["correct_answer"]
            self.question_label.config(text=f"Q{self.q_index + 1}: {question}")
            for i, opt in enumerate(options):
                self.option_buttons[i].config(text=opt, state="normal")
            self.next_button.config(state="disabled")
        else:
            self.show_result()

    def check_answer(self, index):
        selected = self.option_buttons[index].cget("text")
        if selected == self.correct_answer:
            self.score += 1
        for btn in self.option_buttons:
            btn.config(state="disabled")
        self.next_button.config(state="normal")

    def next_question(self):
        self.q_index += 1
        self.display_question()

    def show_result(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        result_text = f"Your Final Score: {self.score}/{len(self.questions)}"
        tk.Label(self.root, text=result_text, font=("Helvetica", 18, "bold"), bg="#f2f2f2").pack(pady=100)
        def save_score(self, username, score):
            self.cursor.execute("INSERT INTO scores (username, score) VALUES (?, ?)", (username, score))
            self.conn.commit()

# --- Run App ---
if __name__== "__main__":
    root = tk.Tk()
    app = QuizApp(root)
    root.mainloop()
