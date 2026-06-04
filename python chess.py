import tkinter as tk
from tkinter import ttk, messagebox
import chess
import random
import time

# -------------------------
# Optional Stockfish
# -------------------------
USE_STOCKFISH = False
STOCKFISH_PATH = "stockfish.exe"

if USE_STOCKFISH:
    import chess.engine

# -------------------------
# Constants
# -------------------------
BOARD_SIZE = 8
SQUARE = 80

LIGHT = "#F0D9B5"
DARK = "#B58863"
HIGHLIGHT = "#FFD54F"

PIECES = {
    'P': '♙', 'R': '♖', 'N': '♘',
    'B': '♗', 'Q': '♕', 'K': '♔',
    'p': '♟', 'r': '♜', 'n': '♞',
    'b': '♝', 'q': '♛', 'k': '♚'
}


class ChessApp:

    def __init__(self, root):
        self.root = root
        self.root.title("One-Man Chess Deluxe")

        self.board = chess.Board()

        self.selected = None
        self.captured_white = []
        self.captured_black = []

        self.white_time = 600
        self.black_time = 600

        self.engine = None

        if USE_STOCKFISH:
            try:
                self.engine = chess.engine.SimpleEngine.popen_uci(
                    STOCKFISH_PATH
                )
            except Exception:
                print("Stockfish not found. Using random AI.")

        self.create_menu()
        self.create_ui()

        self.update_timer()
        self.draw_board()

    # -------------------------
    # UI
    # -------------------------

    def create_menu(self):
        menu = tk.Menu(self.root)

        game_menu = tk.Menu(menu, tearoff=0)

        game_menu.add_command(
            label="New Game",
            command=self.new_game
        )

        game_menu.add_command(
            label="Undo",
            command=self.undo_move
        )

        game_menu.add_separator()

        game_menu.add_command(
            label="Exit",
            command=self.exit_game
        )

        menu.add_cascade(label="Game", menu=game_menu)

        self.root.config(menu=menu)

    def create_ui(self):

        top = ttk.Frame(self.root)
        top.pack()

        self.canvas = tk.Canvas(
            top,
            width=BOARD_SIZE * SQUARE,
            height=BOARD_SIZE * SQUARE
        )
        self.canvas.pack(side=tk.LEFT)

        self.canvas.bind("<Button-1>", self.on_click)

        side = ttk.Frame(top)
        side.pack(side=tk.LEFT, padx=10)

        ttk.Label(
            side,
            text="Captured by White"
        ).pack()

        self.white_capture_label = ttk.Label(
            side,
            font=("Arial", 20)
        )
        self.white_capture_label.pack()

        ttk.Separator(side).pack(fill="x", pady=5)

        ttk.Label(
            side,
            text="Captured by Black"
        ).pack()

        self.black_capture_label = ttk.Label(
            side,
            font=("Arial", 20)
        )
        self.black_capture_label.pack()

        ttk.Separator(side).pack(fill="x", pady=5)

        self.timer_label = ttk.Label(
            side,
            text="10:00 | 10:00",
            font=("Arial", 14)
        )
        self.timer_label.pack(pady=10)

        ttk.Button(
            side,
            text="Undo",
            command=self.undo_move
        ).pack(fill="x")

        ttk.Button(
            side,
            text="New Game",
            command=self.new_game
        ).pack(fill="x", pady=5)

        ttk.Button(
            side,
            text="Exit",
            command=self.exit_game
        ).pack(fill="x")

        self.status = ttk.Label(
            self.root,
            text="White to move",
            anchor="center"
        )
        self.status.pack(fill="x")

    # -------------------------
    # Board Drawing
    # -------------------------

    def draw_board(self):

        self.canvas.delete("all")

        for row in range(8):
            for col in range(8):

                color = LIGHT if (
                    row + col
                ) % 2 == 0 else DARK

                x1 = col * SQUARE
                y1 = row * SQUARE
                x2 = x1 + SQUARE
                y2 = y1 + SQUARE

                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=color,
                    outline=""
                )

        if self.selected is not None:

            row = 7 - chess.square_rank(self.selected)
            col = chess.square_file(self.selected)

            self.canvas.create_rectangle(
                col * SQUARE,
                row * SQUARE,
                (col + 1) * SQUARE,
                (row + 1) * SQUARE,
                outline=HIGHLIGHT,
                width=4
            )

        for square in chess.SQUARES:

            piece = self.board.piece_at(square)

            if piece:

                row = 7 - chess.square_rank(square)
                col = chess.square_file(square)

                self.canvas.create_text(
                    col * SQUARE + SQUARE / 2,
                    row * SQUARE + SQUARE / 2,
                    text=PIECES[piece.symbol()],
                    font=("Arial", 40)
                )

        self.white_capture_label.config(
            text=" ".join(self.captured_white)
        )

        self.black_capture_label.config(
            text=" ".join(self.captured_black)
        )

    # -------------------------
    # Click Handling
    # -------------------------

    def on_click(self, event):

        if self.board.is_game_over():
            return

        col = event.x // SQUARE
        row = event.y // SQUARE

        square = chess.square(col, 7 - row)

        if self.selected is None:

            piece = self.board.piece_at(square)

            if piece and piece.color == chess.WHITE:
                self.selected = square

        else:

            move = chess.Move(self.selected, square)

            if move in self.board.legal_moves:

                captured = self.board.piece_at(square)

                if captured:
                    self.captured_white.append(
                        PIECES[captured.symbol()]
                    )

                self.board.push(move)

                self.selected = None

                self.draw_board()

                self.root.after(
                    500,
                    self.computer_move
                )

                return

            self.selected = None

        self.draw_board()

    # -------------------------
    # AI
    # -------------------------

    def computer_move(self):

        if self.board.is_game_over():
            self.show_result()
            return

        if self.engine:

            result = self.engine.play(
                self.board,
                chess.engine.Limit(time=0.3)
            )

            move = result.move

        else:

            move = random.choice(
                list(self.board.legal_moves)
            )

        captured = self.board.piece_at(move.to_square)

        if captured:
            self.captured_black.append(
                PIECES[captured.symbol()]
            )

        self.board.push(move)

        self.draw_board()

        self.status.config(
            text=f"Computer played {move}"
        )

        if self.board.is_game_over():
            self.show_result()

    # -------------------------
    # Controls
    # -------------------------

    def undo_move(self):

        try:
            self.board.pop()

            if len(self.board.move_stack):
                self.board.pop()

            self.draw_board()

        except:
            pass

    def new_game(self):

        self.board = chess.Board()

        self.selected = None

        self.captured_white.clear()
        self.captured_black.clear()

        self.white_time = 600
        self.black_time = 600

        self.draw_board()

        self.status.config(
            text="New Game Started"
        )

    def exit_game(self):

        if self.engine:
            self.engine.quit()

        self.root.destroy()

    # -------------------------
    # Timers
    # -------------------------

    def update_timer(self):

        if not self.board.is_game_over():

            if self.board.turn == chess.WHITE:
                self.white_time -= 1
            else:
                self.black_time -= 1

            if self.white_time <= 0:
                messagebox.showinfo(
                    "Time",
                    "Black wins on time!"
                )
                return

            if self.black_time <= 0:
                messagebox.showinfo(
                    "Time",
                    "White wins on time!"
                )
                return

        wt = f"{self.white_time//60:02}:{self.white_time%60:02}"
        bt = f"{self.black_time//60:02}:{self.black_time%60:02}"

        self.timer_label.config(
            text=f"White {wt}\nBlack {bt}"
        )

        self.root.after(
            1000,
            self.update_timer
        )

    # -------------------------
    # Game End
    # -------------------------

    def show_result(self):

        messagebox.showinfo(
            "Game Over",
            f"Result: {self.board.result()}"
        )


# -------------------------
# Run
# -------------------------

root = tk.Tk()

app = ChessApp(root)

root.mainloop()