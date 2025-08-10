import tkinter as tk
from tkinter import ttk, scrolledtext
from PIL import Image, ImageTk
import pandas as pd
import os

# Load dataset
df = pd.read_csv("telugu_movies.csv")

# Fill missing text
df["description"] = df["description"].fillna("")
df["genre"] = df["genre"].fillna("")

# Combine features for similarity
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
df["combined"] = df["genre"] + " " + df["description"]
vectorizer = TfidfVectorizer(stop_words="english")
tfidf_matrix = vectorizer.fit_transform(df["combined"])
cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)

def get_recommendations(title, num=3):
    if title not in df["title"].values:
        return ["Movie not found."]
    idx = df.index[df["title"] == title][0]
    sim_scores = list(enumerate(cosine_sim[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    sim_scores = sim_scores[1:num+1]
    movie_indices = [i[0] for i in sim_scores]
    return df.iloc[movie_indices]

# GUI
root = tk.Tk()
root.title("CODSOFT Telugu Movie Recommender")
root.geometry("760x520")
root.configure(bg="#f7fafc")

title_label = tk.Label(root, text="Select a Telugu Movie", font=("Segoe UI", 14, "bold"), bg="#f7fafc")
title_label.pack(pady=10)

frame_top = tk.Frame(root, bg="#f7fafc")
frame_top.pack(pady=5, fill="x")

movie_var = tk.StringVar()
movie_dropdown = ttk.Combobox(frame_top, textvariable=movie_var, values=list(df["title"]), state="readonly", width=50)
movie_dropdown.grid(row=0, column=0, padx=10, sticky="w")

rec_button = tk.Button(frame_top, text="Show Recommendations", command=lambda: show_recommendations(), bg="#4CAF50", fg="white", font=("Segoe UI", 10, "bold"))
rec_button.grid(row=0, column=1, padx=10)

# Main display
display_frame = tk.Frame(root, bg="#f7fafc")
display_frame.pack(pady=10, fill="both", expand=True)

# Selected movie poster area
poster_panel = tk.Label(display_frame, bg="#ffffff", bd=2, relief="groove", width=220, height=300)
poster_panel.grid(row=0, column=0, padx=12, pady=8)

info_panel = tk.Text(display_frame, width=40, height=12, wrap="word", bd=2, relief="groove", font=("Segoe UI", 10))
info_panel.grid(row=0, column=1, padx=6, pady=8, sticky="n")

# Recommendations area
rec_label = tk.Label(display_frame, text="Top 3 Recommendations", font=("Segoe UI", 12, "bold"), bg="#f7fafc")
rec_label.grid(row=1, column=0, columnspan=2, pady=(6,0))

rec_box = scrolledtext.ScrolledText(display_frame, wrap="word", width=90, height=8, font=("Segoe UI", 10))
rec_box.grid(row=2, column=0, columnspan=2, padx=6, pady=6)

# helper to load poster image
def load_poster(path, size=(220,300)):
    if not os.path.exists(path):
        return None
    try:
        img = Image.open(path)
        img.thumbnail(size, Image.Resampling.LANCZOS)  # Updated for new Pillow
        return ImageTk.PhotoImage(img)
    except Exception as e:
        print("Poster load error:", e)
        return None
        


def show_recommendations():
    selected = movie_var.get()
    if not selected:
        return
    movie_row = df[df["title"]==selected].iloc[0]
    # show poster
    poster_path = movie_row["poster"]
    imgtk = load_poster(poster_path)
    if imgtk:
        poster_panel.config(image=imgtk, text="")
        poster_panel.image = imgtk
    else:
        poster_panel.config(text="Poster\nNot\nFound", font=("Segoe UI", 12), image="", compound="center")
        poster_panel.image = None
    # show info
    info_panel.config(state="normal")
    info_panel.delete(1.0, tk.END)
    info_panel.insert(tk.END, f"Title: {movie_row['title']}\n\nGenre: {movie_row['genre']}\n\n{movie_row['description']}")
    info_panel.config(state="disabled")
    # recommendations
    recs = get_recommendations(selected, num=3)
    rec_box.config(state="normal")
    rec_box.delete(1.0, tk.END)
    for idx, row in recs.iterrows():
        rec_box.insert(tk.END, f"Title: {row['title']}\nGenre: {row['genre']}\nPoster file: {row['poster']}\n\n")
    rec_box.config(state="disabled")

root.mainloop()

