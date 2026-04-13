import ttkbootstrap as tb
from ttkbootstrap.constants import *
import tkinter as tk
from tkinter import filedialog, messagebox
import sqlite3
import os
from PIL import Image, ImageTk
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter

APP_PASSWORD = "admin123"

DB = "voting.db"

if not os.path.exists("images"):
    os.makedirs("images")

def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS posts(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS contestants(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id INTEGER,
    name TEXT,
    image TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS votes(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id INTEGER,
    contestant_id INTEGER
    )
    """)

    conn.commit()
    conn.close()

init_db()


class VotingApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Voting System")
        self.root.geometry("900x650")
        self.show_home()

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    def show_home(self):
        self.clear()

        frame = tb.Frame(self.root)
        frame.pack(expand=True)

        tb.Label(frame, text="School Voting System", font=("Helvetica", 30, "bold")).pack(pady=40)

        tb.Button(frame, text="Start Voting", bootstyle="success", width=25,
                  command=self.show_voting_page).pack(pady=10)

        tb.Button(frame, text="Admin Login", bootstyle="danger", width=25,
                  command=self.admin_login).pack(pady=10)

    def admin_login(self):
        self.clear()

        frame = tb.Frame(self.root)
        frame.pack(expand=True)

        tb.Label(frame, text="Admin Login", font=("Helvetica", 25)).pack(pady=20)

        self.pass_entry = tb.Entry(frame, show="*", width=30)
        self.pass_entry.pack(pady=10)

        tb.Button(frame, text="Login", bootstyle="primary", command=self.check_login).pack(pady=10)

        tb.Button(frame, text="Back", command=self.show_home).pack(pady=10)

    def check_login(self):
        if self.pass_entry.get() == APP_PASSWORD:
            self.admin_dashboard()
        else:
            messagebox.showerror("Error", "Wrong Password")

    def admin_dashboard(self):
        self.clear()

        frame = tb.Frame(self.root)
        frame.pack(pady=40)

        tb.Label(frame, text="Admin Dashboard", font=("Helvetica", 26)).pack(pady=20)

        tb.Button(frame, text="Add Post", width=30,
                  command=self.add_post_page).pack(pady=5)

        tb.Button(frame, text="Add Contestant", width=30,
                  command=self.add_contestant_page).pack(pady=5)

        tb.Button(frame, text="See Voting Results", width=30,
                  command=self.results_page).pack(pady=5)
        
        tb.Button(
            frame,
            text="Delete All Voting Data",
            bootstyle="danger",
            width=30,
            command=self.delete_voting_data
        ).pack(pady=5)
        tb.Button(
            frame,
            text="Delete All Contestant Data",
            bootstyle="danger",
            width=30,
            command=self.delete_contestant_data
        ).pack(pady=5)
        tb.Button(
            frame,
            text="Delete All Post Data",
            bootstyle="danger",
            width=30,
            command=self.delete_post_data
        ).pack(pady=5)

        tb.Button(frame, text="Back", command=self.show_home).pack(pady=10)

    def add_post_page(self):
        self.clear()

        frame = tb.Frame(self.root)
        frame.pack(pady=40)

        tb.Label(frame, text="Add Post", font=("Helvetica", 25)).pack(pady=20)

        self.post_entry = tb.Entry(frame, width=40)
        self.post_entry.pack(pady=10)

        tb.Button(frame, text="Save Post", bootstyle="success",
                  command=self.save_post).pack(pady=10)

        tb.Button(frame, text="Back", command=self.admin_dashboard).pack()

    def save_post(self):
        title = self.post_entry.get()

        conn = sqlite3.connect(DB)
        cur = conn.cursor()

        cur.execute("INSERT INTO posts(title) VALUES(?)", (title,))
        conn.commit()
        conn.close()

        messagebox.showinfo("Saved", "Post Added")

    def add_contestant_page(self):
        self.clear()

        frame = tb.Frame(self.root)
        frame.pack(pady=30)

        tb.Label(frame, text="Add Contestant", font=("Helvetica", 24)).pack(pady=20)

        conn = sqlite3.connect(DB)
        cur = conn.cursor()
        cur.execute("SELECT * FROM posts")
        posts = cur.fetchall()
        conn.close()

        self.post_dict = {p[1]: p[0] for p in posts}

        self.post_var = tk.StringVar()

        tb.Label(frame, text="Select Post").pack()
        self.post_menu = tb.Combobox(frame, values=list(self.post_dict.keys()),
                                     textvariable=self.post_var, width=30)
        self.post_menu.pack(pady=5)

        tb.Label(frame, text="Contestant Name").pack()
        self.name_entry = tb.Entry(frame, width=30)
        self.name_entry.pack(pady=5)

        tb.Button(frame, text="Upload Image",
                  command=self.upload_image).pack(pady=10)

        tb.Button(frame, text="Save Contestant",
                  bootstyle="success",
                  command=self.save_contestant).pack(pady=10)

        tb.Button(frame, text="Back", command=self.admin_dashboard).pack()

    def upload_image(self):
        file = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg")])
        self.image_path = file

    def save_contestant(self):

        post = self.post_var.get()
        name = self.name_entry.get()

        post_id = self.post_dict[post]

        filename = os.path.basename(self.image_path)
        dest = os.path.join("images", filename)
        Image.open(self.image_path).save(dest)

        conn = sqlite3.connect(DB)
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO contestants(post_id,name,image) VALUES(?,?,?)",
            (post_id, name, dest)
        )

        conn.commit()
        conn.close()

        messagebox.showinfo("Saved", "Contestant Added")

    def show_voting_page(self):
        self.clear()

        canvas = tk.Canvas(self.root)
        scrollbar = tk.Scrollbar(self.root, command=canvas.yview)

        frame = tb.Frame(canvas)

        frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas_window = canvas.create_window((0, 0), window=frame, anchor="n")
        def center_content(event):
            canvas_width = event.width
            canvas.itemconfig(canvas_window, width=canvas_width)

        canvas.bind("<Configure>", center_content)

        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        conn = sqlite3.connect(DB)
        cur = conn.cursor()

        cur.execute("SELECT * FROM posts")
        posts = cur.fetchall()

        self.vote_vars = {}

        for post in posts:

            # container for each post
            post_frame = tb.Frame(frame)
            post_frame.pack(pady=20, fill="x")
            inner_frame = tb.Frame(post_frame)
            inner_frame.pack(anchor="center")

            # Post title (centered)
            tb.Label(
                inner_frame,
                text=post[1],
                font=("Helvetica", 22, "bold")
            ).pack(pady=10)

            var = tk.IntVar()
            self.vote_vars[post[0]] = var

            cur.execute("SELECT * FROM contestants WHERE post_id=?", (post[0],))
            contestants = cur.fetchall()

            # contestants row (centered)
            row = tb.Frame(inner_frame)
            row.pack()

            for c in contestants:

                c_frame = tb.Frame(row)
                c_frame.pack(side="left", padx=30)

                img = Image.open(c[3]).resize((120, 120))
                photo = ImageTk.PhotoImage(img)

                label = tk.Label(c_frame, image=photo)
                label.image = photo
                label.pack()

                tb.Label(
                    c_frame,
                    text=c[2],
                    font=("Helvetica", 12, "bold")
                ).pack(pady=5)

                tb.Radiobutton(
                    c_frame,
                    variable=var,
                    value=c[0]
                ).pack()

            # horizontal separator
            tb.Separator(frame, orient="horizontal").pack(fill="x", pady=20)

        conn.close()

        tb.Button(frame, text="Submit Vote",
                  bootstyle="success",
                  command=self.submit_vote).pack(pady=30)

    def submit_vote(self):

        conn = sqlite3.connect(DB)
        cur = conn.cursor()

        for post_id, var in self.vote_vars.items():

            contestant = var.get()

            if contestant != 0:
                cur.execute(
                    "INSERT INTO votes(post_id,contestant_id) VALUES(?,?)",
                    (post_id, contestant)
                )

        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Vote Submitted")
        self.show_home()

    def results_page(self):

        self.clear()

        canvas = tk.Canvas(self.root)
        scrollbar = tk.Scrollbar(self.root, command=canvas.yview)

        frame = tb.Frame(canvas)

        frame.bind("<Configure>",
                   lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        canvas.create_window((0, 0), window=frame, anchor="nw")

        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        conn = sqlite3.connect(DB)
        cur = conn.cursor()

        cur.execute("SELECT * FROM posts")
        posts = cur.fetchall()

        for post in posts:

            tb.Label(frame, text=post[1],
                     font=("Helvetica", 22, "bold")).pack(pady=10)

            cur.execute("""
            SELECT contestants.id,contestants.name,contestants.image,
            COUNT(votes.id) as total
            FROM contestants
            LEFT JOIN votes
            ON contestants.id = votes.contestant_id
            WHERE contestants.post_id=?
            GROUP BY contestants.id
            ORDER BY total DESC
            """, (post[0],))

            contestants = cur.fetchall()

            pos = 1

            for c in contestants:

                card = tb.Frame(frame)
                card.pack(pady=5)

                img = Image.open(c[2]).resize((80, 80))
                photo = ImageTk.PhotoImage(img)

                label = tk.Label(card, image=photo)
                label.image = photo
                label.pack(side="left", padx=10)

                text = f"{c[1]}  | Votes: {c[3]}"

                if pos == 1:
                    text += "   🏆 WINNER"
                    tb.Label(card, text=text,
                             bootstyle="success",
                             font=("Helvetica", 12, "bold")
                             ).pack(side="left")

                elif pos == 2:
                    tb.Label(card, text=text + "  Second").pack(side="left")

                elif pos == 3:
                    tb.Label(card, text=text + "  Third").pack(side="left")

                else:
                    tb.Label(card, text=text).pack(side="left")

                pos += 1

        conn.close()

        tb.Button(frame, text="Print Results",
                  bootstyle="primary",
                  command=self.export_pdf).pack(pady=20)

        tb.Button(frame, text="Back",
                  command=self.admin_dashboard).pack()

    def export_pdf(self):

        path = os.path.expanduser("~/Documents/voting_results.pdf")

        doc = SimpleDocTemplate(path, pagesize=letter)

        styles = getSampleStyleSheet()

        elements = []

        conn = sqlite3.connect(DB)
        cur = conn.cursor()

        cur.execute("SELECT * FROM posts")
        posts = cur.fetchall()

        for post in posts:

            elements.append(Paragraph(post[1], styles['Title']))
            elements.append(Spacer(1, 20))

            cur.execute("""
            SELECT contestants.name,contestants.image,
            COUNT(votes.id) as total
            FROM contestants
            LEFT JOIN votes
            ON contestants.id=votes.contestant_id
            WHERE contestants.post_id=?
            GROUP BY contestants.id
            ORDER BY total DESC
            """, (post[0],))

            for c in cur.fetchall():

                elements.append(RLImage(c[1], width=80, height=80))
                elements.append(Paragraph(f"{c[0]}  Votes: {c[2]}", styles['Normal']))
                elements.append(Spacer(1, 10))

        doc.build(elements)

        conn.close()

        messagebox.showinfo("PDF Saved", f"Saved to {path}")


    def delete_voting_data(self):

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "This will delete ALL voting data including posts, contestants, and votes.\n\nAre you sure?"
        )

        if not confirm:
            return

        conn = sqlite3.connect(DB)
        cur = conn.cursor()

        cur.execute("DELETE FROM votes")
        

        conn.commit()
        conn.close()

        messagebox.showinfo("Reset Complete", "All voting data has been deleted.")


    def delete_contestant_data(self):

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "This will delete ALL contestant data including contestants and votes.\n\nAre you sure?"
        )

        if not confirm:
            return

        conn = sqlite3.connect(DB)
        cur = conn.cursor()

        cur.execute("DELETE FROM contestants")
        

        conn.commit()
        conn.close()

        messagebox.showinfo("Reset Complete", "All contestant data has been deleted.")

    def delete_post_data(self):

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "This will delete ALL post data .\n\nAre you sure?"
        )

        if not confirm:
            return

        conn = sqlite3.connect(DB)
        cur = conn.cursor()

        cur.execute("DELETE FROM posts")
        

        conn.commit()
        conn.close()

        messagebox.showinfo("Reset Complete", "All post data has been deleted.")

root = tb.Window(themename="superhero")
app = VotingApp(root)
root.mainloop()