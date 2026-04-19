import sqlite3
import requests
import tkinter as tk
from tkinter import messagebox

class Database:
    def __init__(self):
        self.connection = sqlite3.connect("itstep_DB.sl3")
        self.cursor = self.connection.cursor()
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS sites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT
        );
        """)
        self.connection.commit()

        self.insert_default_sites()

    def insert_default_sites(self):
        self.cursor.execute("SELECT COUNT(*) FROM sites;")
        count = self.cursor.fetchone()[0]

        if count == 0:
            default_sites = [
                "https://www.wikipedia.org",
                "https://www.python.org",
                "https://www.bbc.com",
                "https://stackoverflow.com"
            ]

            for site in default_sites:
                self.cursor.execute("INSERT INTO sites (url) VALUES (?);", (site,))
            self.connection.commit()

    def add_site(self, url):
        self.cursor.execute("INSERT INTO sites (url) VALUES (?);", (url,))
        self.connection.commit()

    def get_sites(self):
        self.cursor.execute("SELECT url FROM sites;")
        return self.cursor.fetchall()

    def clear(self):
        self.cursor.execute("DELETE FROM sites;")
        self.connection.commit()


class Parser:
    def search_word(self, url, word):
        try:
            response = requests.get(url, timeout=5)
            return response.text.lower().count(word.lower())
        except:
            return 0


class App:
    def __init__(self, root):
        self.db = Database()
        self.parser = Parser()

        root.title("Пошук по сайтах")

        tk.Label(root, text="URL сайту:").pack()
        self.url_entry = tk.Entry(root, width=40)
        self.url_entry.pack(pady=5)

        tk.Button(root, text="Додати сайт", command=self.add_site).pack(pady=5)

        tk.Label(root, text="Слово для пошуку:").pack()
        self.word_entry = tk.Entry(root, width=40)
        self.word_entry.pack(pady=5)

        tk.Button(root, text="Пошук", command=self.search).pack(pady=5)
        tk.Button(root, text="Очистити БД", command=self.clear_db).pack(pady=5)

    def add_site(self):
        url = self.url_entry.get()
        if url:
            self.db.add_site(url)
            messagebox.showinfo("Успіх", "Сайт додано")
            print(f"[ДОДАНО] {url}")  # 👉 вивід у консоль
            self.url_entry.delete(0, tk.END)

    def search(self):
        word = self.word_entry.get()
        results = []

        print("\n--- СПИСОК САЙТІВ ---")
        for (url,) in self.db.get_sites():
            print(url)

            count = self.parser.search_word(url, word)
            results.append((url, count))

        results.sort(key=lambda x: x[1], reverse=True)

        print("\n--- РЕЗУЛЬТАТИ ПОШУКУ ---")
        for url, count in results:
            print(f"{url} — {count} входжень")

    def clear_db(self):
        self.db.clear()
        messagebox.showinfo("Увага", "Базу даних очищено")
        print("[БД ОЧИЩЕНО]")


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()