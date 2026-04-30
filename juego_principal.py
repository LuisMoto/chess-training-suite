# juego_principal.py

import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk

from config import IMAGES_DIR
from logica_ajedrez import Game
from style import STYLE, create_styled_button

class ChessApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Ajedrez")
        self.root.configure(bg=STYLE["BG_COLOR"])
        self.root.geometry("1000x700")
        self.root.minsize(960, 680)

        self.square_size = 80
        self.rows, self.cols = 8, 8
        
        self.game = Game()
        self.images = {}
        self.selected_piece_pos = None
        self.valid_moves = []
        self.highlight_img = None
        self.drag_data = {"x": 0, "y": 0, "item": None, "piece": None}
        
        self.promotion_options_coords = []

        self.load_images()
        self.create_widgets()
        self.draw_board()
        self.update_status()

    def load_images(self):
        """Carga las imágenes usando la ruta relativa del config.py"""
        pieces = ['wP','wR','wN','wB','wQ','wK','bP','bR','bN','bB','bQ','bK']
        for piece in pieces:
            try:

                path = IMAGES_DIR / f"{piece}.png"
                image = Image.open(path).convert("RGBA")
                image = image.resize((self.square_size, self.square_size), Image.LANCZOS)
                self.images[piece] = ImageTk.PhotoImage(image)
            except FileNotFoundError:
                messagebox.showerror("Error", f"No se pudo cargar {piece}.png en {path}")
                self.root.destroy()
                return

    def create_widgets(self):
        self.main_frame = tk.Frame(self.root, bg=STYLE["BG_COLOR"])
        self.main_frame.pack(expand=True)
        self.canvas = tk.Canvas(self.main_frame, width=self.rows*self.square_size, 
                                height=self.cols*self.square_size, highlightthickness=0)
        self.canvas.grid(row=0, column=0, padx=(0, 20))
        
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)

        self.panel_frame = tk.Frame(self.main_frame, bg=STYLE["PANEL_BG"], width=280)
        self.panel_frame.grid(row=0, column=1, sticky="ns")
        self.panel_frame.grid_propagate(False)
        
        tk.Label(self.panel_frame, text="PARTIDA", font=STYLE["FONT_MAIN_TITLE"], 
                 bg=STYLE["PANEL_BG"], fg=STYLE["FG_COLOR"]).pack(pady=20, padx=20, anchor="w")
        
        self.status_label = tk.Label(self.panel_frame, text="", font=STYLE["FONT_SUBTITLE"], 
                                     bg=STYLE["PANEL_BG"], fg=STYLE["FG_COLOR"])
        self.status_label.pack(pady=10, padx=20, anchor="w")
        
        tk.Frame(self.panel_frame, height=2, bg=STYLE["BG_COLOR"]).pack(pady=20, fill="x")
        
        self.new_game_button = create_styled_button(self.panel_frame, "Nueva Partida", self.reset_game)
        self.new_game_button.pack(pady=10, padx=20, fill="x")
        
        self.undo_button = create_styled_button(self.panel_frame, "Deshacer movimiento", self.undo_move)
        self.undo_button.pack(pady=10, padx=20, fill="x")

    def draw_board(self):
        self.canvas.delete("all")
        king_pos_in_check = None
        
        if self.game.turn and self.game.is_king_in_check(self.game.board, self.game.turn):
            king_pos_in_check = self.game.white_king_pos if self.game.turn == 'w' else self.game.black_king_pos
            
        for row in range(self.rows):
            for col in range(self.cols):
                color = STYLE["BOARD_LIGHT"] if (row + col) % 2 == 0 else STYLE["BOARD_DARK"]

                self.canvas.create_rectangle(col*self.square_size, row*self.square_size, 
                                             (col+1)*self.square_size, (row+1)*self.square_size, 
                                             fill=color, outline="")
                
                if (row, col) == king_pos_in_check:
                     self.canvas.create_rectangle(col*self.square_size, row*self.square_size, 
                                                  (col+1)*self.square_size, (row+1)*self.square_size, 
                                                  fill=STYLE["CHECK_SQUARE_COLOR"], outline="")
        
        if self.selected_piece_pos:
            row, col = self.selected_piece_pos
            hex_color = STYLE["HIGHLIGHT_COLOR"].lstrip('#')
            rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            rect_image = Image.new('RGBA', (self.square_size, self.square_size), rgb + (128,))
            self.highlight_img = ImageTk.PhotoImage(rect_image)
            self.canvas.create_image(col*self.square_size, row*self.square_size, anchor='nw', image=self.highlight_img)
            
            for r_val, c_val in self.valid_moves: 
                self.draw_circle(c_val, r_val, self.square_size)
                
        for row in range(self.rows):
            for col in range(self.cols):
                piece = self.game.board[row][col]
                if piece: 
                    self.canvas.create_image(col*self.square_size + self.square_size//2, 
                                             row*self.square_size + self.square_size//2, 
                                             image=self.images[piece])
        
        if self.game.pending_promotion:
            self._draw_promotion_menu()

    def draw_circle(self, c, r, size):
        x0 = c * size + size // 2
        y0 = r * size + size // 2
        radius = size // 6
        
        if self.game.board[r][c] == "": 
            self.canvas.create_oval(x0-radius, y0-radius, x0+radius, y0+radius, 
                                    fill=STYLE["HIGHLIGHT_COLOR"], outline="")
        else: 
            self.canvas.create_oval(x0-size/2+3, y0-size/2+3, x0+size/2-3, y0+size/2-3, 
                                    outline=STYLE["HIGHLIGHT_COLOR"], width=4)

    def on_press(self, event):
        if self.game.pending_promotion:
            self.handle_promotion_click(event)
            return
        
        if self.game.game_over: 
            return
            
        col = event.x // self.square_size
        row = event.y // self.square_size
        piece = self.game.board[row][col]
        
        if piece and piece[0] == self.game.turn:
            self.selected_piece_pos = (row, col)
            self.valid_moves = self.game.get_valid_moves((row, col))
            self.drag_data["piece"] = piece
            self.drag_data["item"] = self.canvas.create_image(event.x, event.y, image=self.images[piece])
            self.draw_board()

    def on_drag(self, event):
        if self.drag_data["item"]: 
            self.canvas.coords(self.drag_data["item"], event.x, event.y)

    def on_release(self, event):
        if self.game.pending_promotion: 
            return 

        if not self.drag_data["item"]: 
            if self.selected_piece_pos:
                col = event.x // self.square_size
                row = event.y // self.square_size
                if (row, col) in self.valid_moves:
                    self.game.move_piece(self.selected_piece_pos, (row, col))
                
                self.selected_piece_pos = None
                self.valid_moves = []
            
            self.draw_board()
            self.update_status()
            return

        self.canvas.delete(self.drag_data["item"])
        col = event.x // self.square_size
        row = event.y // self.square_size

        if self.selected_piece_pos == (row, col): 
            self.drag_data = {"x": 0, "y": 0, "item": None, "piece": None}
            self.draw_board()
            return

        if (row, col) in self.valid_moves:
            self.game.move_piece(self.selected_piece_pos, (row, col))
        
        self.selected_piece_pos = None
        self.valid_moves = []
        self.drag_data = {"x": 0, "y": 0, "item": None, "piece": None}
        self.draw_board()
        self.update_status()

    def _draw_promotion_menu(self):
        self.promotion_options_coords = []
        pos_str, color = self.game.pending_promotion
        row, col = int(pos_str[0]), int(pos_str[1])
        opciones = ["Q", "R", "B", "N"]
        
        direction = 1 if color == 'w' else -1
        
        self.canvas.create_rectangle(col * self.square_size, row * self.square_size,
                                     col * self.square_size + self.square_size, 
                                     row * self.square_size + (self.square_size * len(opciones) * direction),
                                     fill=STYLE["PANEL_BG"], stipple="gray50", outline="white")

        for i, piece_type in enumerate(opciones):
            key = color + piece_type
            y_pos = (row + i * direction) * self.square_size
            
            if key in self.images:
                self.canvas.create_image(col * self.square_size, y_pos, anchor="nw", image=self.images[key])
            
            coords = (col * self.square_size, y_pos, 
                      col * self.square_size + self.square_size, y_pos + self.square_size)
            self.promotion_options_coords.append((piece_type, coords))

    def handle_promotion_click(self, event):
        pos_str, color = self.game.pending_promotion
        choice_made = False
        
        for piece_type, (x0, y0, x1, y1) in self.promotion_options_coords:
            if x0 <= event.x < x1 and y0 <= event.y < y1:
                self.game.promote_pawn(pos_str, piece_type)
                choice_made = True
                break
        
        if not choice_made:
            self.game.undo_last_move()
        
        self.promotion_options_coords = []
        self.game.pending_promotion = None
        self.draw_board()
        self.update_status()

    def update_status(self):
        message = ""
        if self.game.game_over:
            if self.game.winner == "Stalemate": 
                message = "¡Ahogado!\nLa partida es tablas."
            elif "Draw" in self.game.winner: 
                message = "Tablas.\n" + self.game.winner
            else: 
                message = f"¡Jaque Mate!\nGanan las {'Blancas' if self.game.winner == 'w' else 'Negras'}."
        else:
            message = f"Turno de las {'Blancas' if self.game.turn == 'w' else 'Negras'}"
            if self.game.turn and self.game.is_king_in_check(self.game.board, self.game.turn):
                message += "\n¡El rey está en Jaque!"
        self.status_label.config(text=message)

    def reset_game(self):
        if messagebox.askokcancel("Confirmar", "¿Empezar una nueva partida?"):
            self.game = Game()
            self.selected_piece_pos = None
            self.valid_moves = []
            self.drag_data = {"x": 0, "y": 0, "item": None, "piece": None}
            self.promotion_options_coords = []
            self.draw_board()
            self.update_status()
    
    def undo_move(self):
        if self.game.undo_last_move():
            self.selected_piece_pos = None
            self.valid_moves = []
            self.game.pending_promotion = None
            self.draw_board()
            self.update_status()

if __name__ == "__main__":
    root = tk.Tk()
    app = ChessApp(root)
    root.mainloop()