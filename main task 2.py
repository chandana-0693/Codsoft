import tkinter as tk
from tkinter import messagebox
from functools import partial
import winsound       # Windows-only (built-in) for wav playback
import os
import sys

# optional: animated GIF support via Pillow
try:
    from PIL import Image, ImageTk, ImageSequence
    PIL_AVAILABLE = True
except Exception:
    PIL_AVAILABLE = False

# ------- Game settings -------
PLAYER = "X"   # human
AI = "O"       # computer
EMPTY = ""

# Colors / styles
BG_COLOR = "#f0f8ff"         # aliceblue
BTN_BG = "#ffffff"
X_COLOR = "#d9534f"          # red-ish
O_COLOR = "#0275d8"          # blue-ish
WIN_COLOR = "#5cb85c"        # green to highlight winning line
LINE_COLOR = "#343a40"
STATUS_COLORS = ["#343a40", "#ff6b6b", "#3b82f6", "#2dd4bf"]

# Assets (files you must place alongside main.py)
ICON_FILE = "icon.ico"
CONFETTI_GIF = "confetti.gif"
WIN_SOUND = "win.wav"
LOSE_SOUND = "lose.wav"
DRAW_SOUND = "draw.wav"

# ------- Tic-Tac-Toe logic -------
def check_winner(board):
    wins = [
        (0,1,2),(3,4,5),(6,7,8),  # rows
        (0,3,6),(1,4,7),(2,5,8),  # cols
        (0,4,8),(2,4,6)           # diags
    ]
    for a,b,c in wins:
        if board[a] == board[b] == board[c] != EMPTY:
            return board[a], (a,b,c)
    if all(cell != EMPTY for cell in board):
        return "Draw", None
    return None, None

def minimax(board, is_maximizing):
    winner, _ = check_winner(board)
    if winner == AI:
        return 1, None
    if winner == PLAYER:
        return -1, None
    if winner == "Draw":
        return 0, None

    if is_maximizing:
        best_score = -999
        best_move = None
        for i in range(9):
            if board[i] == EMPTY:
                board[i] = AI
                score, _ = minimax(board, False)
                board[i] = EMPTY
                if score > best_score:
                    best_score = score
                    best_move = i
        return best_score, best_move
    else:
        best_score = 999
        best_move = None
        for i in range(9):
            if board[i] == EMPTY:
                board[i] = PLAYER
                score, _ = minimax(board, True)
                board[i] = EMPTY
                if score < best_score:
                    best_score = score
                    best_move = i
        return best_score, best_move

# ------- Sound helper (Windows) -------
def play_sound(filename):
    """Play a WAV file. Silently ignore if file missing or on non-Windows."""
    try:
        if os.path.exists(filename):
            winsound.PlaySound(filename, winsound.SND_FILENAME | winsound.SND_ASYNC)
    except Exception:
        pass

# ------- GIF popup for celebration -------
def show_confetti_popup(parent):
    """Show confetti gif in a small popup. Requires confetti.gif and Pillow for animation.
       If Pillow is missing, show a simple messagebox instead."""
    if not os.path.exists(CONFETTI_GIF):
        # fallback
        try:
            messagebox.showinfo("Celebration", "🎉 You win! 🎉")
        except:
            pass
        return

    if PIL_AVAILABLE:
        popup = tk.Toplevel(parent)
        popup.title("Congratulations!")
        popup.geometry("360x260")
        try:
            popup.iconbitmap(ICON_FILE)
        except Exception:
            pass
        canvas = tk.Label(popup, bg="white")
        canvas.pack(expand=True, fill="both")

        # load frames
        img = Image.open(CONFETTI_GIF)
        frames = []
        try:
            for frame in ImageSequence.Iterator(img):
                frame = frame.convert("RGBA")
                frame = frame.resize((320, 220), Image.ANTIALIAS)
                frames.append(ImageTk.PhotoImage(frame))
        except Exception:
            frames = [ImageTk.PhotoImage(img)]

        def animate(counter=0):
            canvas.config(image=frames[counter % len(frames)])
            popup.after(80, animate, counter+1)

        animate()
        # auto-close after 3.5s
        popup.after(3500, popup.destroy)
    else:
        # Pillow not installed -> static or message
        try:
            messagebox.showinfo("Celebration", "🎉 You win! 🎉 (install pillow for animated GIF)")
        except:
            pass

# ------- GUI -------
class TicTacToeApp:
    def __init__(self, root):
        self.root = root
        root.title("CODSOFT Tic-Tac-Toe (Fancy)")
        root.configure(bg=BG_COLOR)
        try:
            if os.path.exists(ICON_FILE):
                root.iconbitmap(ICON_FILE)
        except Exception:
            pass

        self.board = [EMPTY]*9
        self.buttons = []
        self.game_over = False
        self.status_color_index = 0

        # Title
        title = tk.Label(root, text="Tic-Tac-Toe", font=("Segoe UI", 20, "bold"),
                         bg=BG_COLOR, fg=LINE_COLOR)
        title.grid(row=0, column=0, columnspan=3, pady=(10,2))

        # Status label (animated color)
        self.status = tk.Label(root, text="Your turn (X)", font=("Segoe UI", 13, "bold"),
                               bg=BG_COLOR, fg=STATUS_COLORS[0])
        self.status.grid(row=1, column=0, columnspan=3, pady=(0,10))
        self.animate_status()

        # Grid buttons with subtle gradient-like look (simulated)
        for i in range(9):
            btn = tk.Button(root, text="", font=("Segoe UI", 28, "bold"),
                            width=4, height=2, bg=BTN_BG, bd=2,
                            activebackground=BTN_BG,
                            relief="raised",
                            command=partial(self.player_move, i))
            row = 2 + i//3
            col = i%3
            btn.grid(row=row, column=col, padx=8, pady=8)
            self.buttons.append(btn)

        # Controls frame
        ctrl_frame = tk.Frame(root, bg=BG_COLOR)
        ctrl_frame.grid(row=5, column=0, columnspan=3, pady=(10,12))

        restart_btn = tk.Button(ctrl_frame, text="Restart", font=("Segoe UI", 11, "bold"),
                                bg="#ffc107", command=self.restart)
        restart_btn.pack(side="left", padx=8)

        ai_first_btn = tk.Button(ctrl_frame, text="Let AI Start", font=("Segoe UI", 11),
                                 bg="#6c757d", fg="white", command=self.ai_first)
        ai_first_btn.pack(side="left", padx=8)

        explain_btn = tk.Button(ctrl_frame, text="How AI plays", font=("Segoe UI", 11),
                                bg="#17a2b8", fg="white", command=self.show_explain)
        explain_btn.pack(side="left", padx=8)

    def animate_status(self):
        # change color slowly for liveliness
        self.status_color_index = (self.status_color_index + 1) % len(STATUS_COLORS)
        self.status.config(fg=STATUS_COLORS[self.status_color_index])
        self.root.after(700, self.animate_status)

    def player_move(self, index):
        if self.game_over or self.board[index] != EMPTY:
            return
        self.set_move(index, PLAYER)
        winner, line = check_winner(self.board)
        if winner:
            self.end_game(winner, line)
            return
        # AI move
        self.status.config(text="AI is thinking...")
        self.root.update_idletasks()
        self.root.after(300, self.ai_move)

    def ai_move(self):
        if self.game_over:
            return
        _, move = minimax(self.board, True)
        if move is not None:
            self.set_move(move, AI)
        winner, line = check_winner(self.board)
        if winner:
            self.end_game(winner, line)
            return
        self.status.config(text="Your turn (X)")

    def set_move(self, index, who):
        self.board[index] = who
        btn = self.buttons[index]
        btn.config(text=who)
        if who == PLAYER:
            btn.config(fg=X_COLOR, relief="sunken")
        else:
            btn.config(fg=O_COLOR, relief="sunken")
        btn.config(state="disabled")

    def end_game(self, winner, line):
        self.game_over = True
        if winner == "Draw":
            self.status.config(text="It's a Draw!")
            play_sound(DRAW_SOUND)
            messagebox.showinfo("Result", "It's a Draw!")
        else:
            # highlight winning buttons
            for i in line:
                self.buttons[i].config(bg=WIN_COLOR)
            if winner == PLAYER:
                self.status.config(text="You Win! 🎉")
                play_sound(WIN_SOUND)
                # show confetti GIF in popup
                show_confetti_popup(self.root)
                messagebox.showinfo("Result", "Congratulations! You win!")
            else:
                self.status.config(text="AI Wins! 🤖")
                play_sound(LOSE_SOUND)
                messagebox.showinfo("Result", "AI wins! Better luck next time.")

        # disable leftover buttons
        for btn in self.buttons:
            btn.config(state="disabled")

    def restart(self):
        self.board = [EMPTY]*9
        self.game_over = False
        for btn in self.buttons:
            btn.config(text="", state="normal", bg=BTN_BG, fg=LINE_COLOR, relief="raised")
        self.status.config(text="Your turn (X)")

    def ai_first(self):
        self.restart()
        self.status.config(text="AI is thinking...")
        self.root.update_idletasks()
        self.root.after(400, self.ai_move)

    def show_explain(self):
        msg = (
            "AI uses Minimax algorithm to examine all possible moves and chooses the best one.\n\n"
            "It plays optimally and therefore cannot be beaten, only tied.\n\n"
            "You are X (red) and AI is O (blue)."
        )
        messagebox.showinfo("How AI Plays", msg)

if __name__ == "__main__":
    root = tk.Tk()
    app = TicTacToeApp(root)
    root.mainloop()
