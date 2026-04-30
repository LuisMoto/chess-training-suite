# editor_posiciones.py

import tkinter as tk
from tkinter import messagebox, StringVar, IntVar, filedialog
from PIL import Image, ImageTk

from config import IMAGES_DIR
from logica_ajedrez import Game
from style import STYLE, create_styled_button

class AnalysisBoardApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Tablero de Análisis")
        self.root.configure(bg=STYLE["BG_COLOR"])
        self.root.geometry("1100x700")
        self.root.minsize(1050, 680)

        self.square_size = 80
        self.rows, self.cols = 8, 8
        self.game = Game()
        self.images = {}
        self.pillow_images = {}
        
        self.mode = 'edit'
        self.selected_piece_from_panel = None
        self.selected_piece_pos = None
        self.valid_moves = []
        self.drag_data = {"x": 0, "y": 0, "item": None, "piece": None}
        self.highlight_img = None
        
        self.load_images()
        self.create_widgets()
        self.update_ui_for_mode()
        self.draw_board()

    def load_images(self):
        """Carga las imágenes usando la ruta relativa del config.py"""
        pieces = ['wP','wR','wN','wB','wQ','wK','bP','bR','bN','bB','bQ','bK']
        try:
            for piece in pieces:
                path = IMAGES_DIR / f"{piece}.png"
                pil_image = Image.open(path).convert("RGBA")
                pil_image = pil_image.resize((self.square_size, self.square_size), Image.LANCZOS)
                self.pillow_images[piece] = pil_image
                self.images[piece] = ImageTk.PhotoImage(pil_image)
        except FileNotFoundError:
            messagebox.showerror("Error de Ruta", f"No se pudo encontrar la pieza '{piece}.png'.\n\nRevisa la ruta en config.py.")
            self.root.destroy()

    def create_widgets(self):
        self.main_frame = tk.Frame(self.root, bg=STYLE["BG_COLOR"])
        self.main_frame.pack(expand=True)
        
        self.canvas = tk.Canvas(self.main_frame, width=self.rows*self.square_size, 
                                height=self.cols*self.square_size, highlightthickness=0)
        self.canvas.grid(row=0, column=0, padx=20)
        
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<Button-3>", self.on_board_right_click)
        
        self.panel_frame = tk.Frame(self.main_frame, bg=STYLE["PANEL_BG"], width=350)
        self.panel_frame.grid(row=0, column=1, sticky="ns")
        self.panel_frame.grid_propagate(False)
        
        tk.Label(self.panel_frame, text="SELECCIONAR PIEZA", font=STYLE["FONT_MAIN_TITLE"], 
                 bg=STYLE["PANEL_BG"], fg=STYLE["FG_COLOR"]).pack(pady=(20,10), padx=20, anchor="w")
        
        self.pieces_panel = tk.Frame(self.panel_frame, bg=STYLE["PANEL_BG"])
        self.pieces_panel.pack(padx=20, pady=10)
        
        white_pieces = ['wK','wQ','wR','wB','wN','wP']
        black_pieces = ['bK','bQ','bR','bB','bN','bP']
        self.piece_buttons = {}
        
        for i, p in enumerate(white_pieces): 
            self.piece_buttons[p] = tk.Button(self.pieces_panel, image=self.images[p], bg=STYLE["BOARD_DARK"], 
                                              relief="flat", command=lambda p=p: self.select_piece_from_panel(p))
            self.piece_buttons[p].grid(row=0, column=i, padx=2, pady=2)
            
        for i, p in enumerate(black_pieces): 
            self.piece_buttons[p] = tk.Button(self.pieces_panel, image=self.images[p], bg=STYLE["BOARD_DARK"], 
                                              relief="flat", command=lambda p=p: self.select_piece_from_panel(p))
            self.piece_buttons[p].grid(row=1, column=i, padx=2, pady=2)
            
        self.delete_button = tk.Button(self.panel_frame, text="Borrar Pieza (Goma)", command=self.select_delete_tool, 
                                       bg=STYLE["BTN_GREY"], fg=STYLE["FG_COLOR"], activebackground=STYLE["BTN_GREY_HOVER"], 
                                       font=STYLE["FONT_NORMAL_BOLD"], relief='flat', borderwidth=0, pady=5, padx=10)
        self.delete_button.pack(pady=(5,0), padx=20, fill="x")
        
        tk.Frame(self.panel_frame, height=2, bg=STYLE["BG_COLOR"]).pack(pady=10, fill="x")
        
        self.mode_button = create_styled_button(self.panel_frame, "Cambiar a Modo Análisis", self.toggle_mode)
        self.mode_button.pack(pady=5, padx=20, fill="x")
        
        nav_frame = tk.Frame(self.panel_frame, bg=STYLE["PANEL_BG"])
        nav_frame.pack(pady=5, padx=20)
        
        self.back_button = create_styled_button(nav_frame, "<", self.go_back)
        self.back_button.pack(side="left", padx=5)
        
        self.forward_button = create_styled_button(nav_frame, ">", self.go_forward)
        self.forward_button.pack(side="left", padx=5)
        
        tk.Frame(self.panel_frame, height=2, bg=STYLE["BG_COLOR"]).pack(pady=10, fill="x")
        
        tk.Label(self.panel_frame, text="OPCIONES DE JUEGO", font=STYLE["FONT_MAIN_TITLE"], 
                 bg=STYLE["PANEL_BG"], fg=STYLE["FG_COLOR"]).pack(pady=10, padx=20, anchor="w")
        
        options_frame = tk.Frame(self.panel_frame, bg=STYLE["PANEL_BG"])
        options_frame.pack(padx=20, pady=10, anchor="w")
        
        self.turn_var = StringVar(value=self.game.turn)
        tk.Label(options_frame, text="Turno:", font=STYLE["FONT_NORMAL_BOLD"], 
                 bg=STYLE["PANEL_BG"], fg=STYLE["FG_COLOR"]).grid(row=0, column=0, sticky="w", pady=5)
                 
        tk.Radiobutton(options_frame, text="Blancas", variable=self.turn_var, value='w', bg=STYLE["PANEL_BG"], 
                       fg=STYLE["FG_COLOR"], selectcolor=STYLE["BG_COLOR"], activebackground=STYLE["PANEL_BG"]).grid(row=0, column=1)
        tk.Radiobutton(options_frame, text="Negras", variable=self.turn_var, value='b', bg=STYLE["PANEL_BG"], 
                       fg=STYLE["FG_COLOR"], selectcolor=STYLE["BG_COLOR"], activebackground=STYLE["PANEL_BG"]).grid(row=0, column=2)
                       
        tk.Label(options_frame, text="Enroques:", font=STYLE["FONT_NORMAL_BOLD"], bg=STYLE["PANEL_BG"], 
                 fg=STYLE["FG_COLOR"]).grid(row=1, column=0, columnspan=3, sticky="w", pady=(10,0))
                 
        self.castling_vars = {"K": IntVar(value=1), "Q": IntVar(value=1), "k": IntVar(value=1), "q": IntVar(value=1)}
        
        tk.Label(options_frame, text="Blancas:", font=STYLE["FONT_NORMAL"], bg=STYLE["PANEL_BG"], 
                 fg=STYLE["FG_COLOR"]).grid(row=2, column=0, sticky="w")
        tk.Checkbutton(options_frame, text="0-0", variable=self.castling_vars["K"], bg=STYLE["PANEL_BG"], 
                       fg=STYLE["FG_COLOR"], selectcolor=STYLE["BG_COLOR"]).grid(row=2, column=1)
        tk.Checkbutton(options_frame, text="0-0-0", variable=self.castling_vars["Q"], bg=STYLE["PANEL_BG"], 
                       fg=STYLE["FG_COLOR"], selectcolor=STYLE["BG_COLOR"]).grid(row=2, column=2)
                       
        tk.Label(options_frame, text="Negras:", font=STYLE["FONT_NORMAL"], bg=STYLE["PANEL_BG"], 
                 fg=STYLE["FG_COLOR"]).grid(row=3, column=0, sticky="w")
        tk.Checkbutton(options_frame, text="0-0", variable=self.castling_vars["k"], bg=STYLE["PANEL_BG"], 
                       fg=STYLE["FG_COLOR"], selectcolor=STYLE["BG_COLOR"]).grid(row=3, column=1)
        tk.Checkbutton(options_frame, text="0-0-0", variable=self.castling_vars["q"], bg=STYLE["PANEL_BG"], 
                       fg=STYLE["FG_COLOR"], selectcolor=STYLE["BG_COLOR"]).grid(row=3, column=2)
                       
        tk.Frame(self.panel_frame, height=2, bg=STYLE["BG_COLOR"]).pack(pady=20, fill="x")

        create_styled_button(self.panel_frame, "Exportar como JPG", self.export_to_jpg).pack(pady=5, padx=20, fill="x")
        create_styled_button(self.panel_frame, "Exportar FEN", self.export_fen).pack(pady=5, padx=20, fill="x")
        create_styled_button(self.panel_frame, "Limpiar Tablero", self.clear_board).pack(pady=5, padx=20, fill="x")
        create_styled_button(self.panel_frame, "Posición Inicial", self.reset_board).pack(pady=5, padx=20, fill="x")

    def draw_board(self):
        self.canvas.delete("all")
        for r in range(self.rows):
            for c in range(self.cols):
                color = STYLE["BOARD_LIGHT"] if (r + c) % 2 == 0 else STYLE["BOARD_DARK"]
                self.canvas.create_rectangle(c*self.square_size, r*self.square_size, 
                                             (c+1)*self.square_size, (r+1)*self.square_size, 
                                             fill=color, outline="")
                                             
        if self.mode == 'analysis' and self.selected_piece_pos:
            r, c = self.selected_piece_pos
            hex_color = STYLE["HIGHLIGHT_COLOR"].lstrip('#')
            rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            rect_image = Image.new('RGBA', (self.square_size, self.square_size), rgb + (128,))
            self.highlight_img = ImageTk.PhotoImage(rect_image)
            self.canvas.create_image(c*self.square_size, r*self.square_size, anchor='nw', image=self.highlight_img)
            
            for r_val, c_val in self.valid_moves:
                x0 = c_val*self.square_size + self.square_size//2
                y0 = r_val*self.square_size + self.square_size//2
                radius = self.square_size//6
                if self.game.board[r_val][c_val] == "": 
                    self.canvas.create_oval(x0-radius, y0-radius, x0+radius, y0+radius, 
                                            fill=STYLE["HIGHLIGHT_COLOR"], outline="")
                else: 
                    self.canvas.create_oval(x0-self.square_size/2+3, y0-self.square_size/2+3, 
                                            x0+self.square_size/2-3, y0+self.square_size/2-3, 
                                            outline=STYLE["HIGHLIGHT_COLOR"], width=4)
                                            
        for r in range(self.rows):
            for c in range(self.cols):
                is_dragged_piece = self.mode == 'analysis' and self.drag_data["item"] and (r, c) == self.selected_piece_pos
                if not is_dragged_piece:
                    piece = self.game.board[r][c]
                    if piece: 
                        self.canvas.create_image(c*self.square_size + self.square_size//2, 
                                                 r*self.square_size + self.square_size//2, 
                                                 image=self.images[piece])
                                                 
        if self.mode == 'analysis' and self.game.pending_promotion: 
            self._draw_promotion_menu()

    def export_to_jpg(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".jpg",
            filetypes=[("JPEG files", "*.jpg"), ("PNG files", "*.png"), ("All files", "*.*")],
            title="Guardar posición como imagen"
        )
        if not file_path: 
            return
            
        board_size = self.rows * self.square_size
        board_image = Image.new("RGB", (board_size, board_size))

        for r in range(self.rows):
            for c in range(self.cols):
                color = STYLE["BOARD_LIGHT"] if (r + c) % 2 == 0 else STYLE["BOARD_DARK"]
                square = Image.new("RGB", (self.square_size, self.square_size), color)
                board_image.paste(square, (c * self.square_size, r * self.square_size))
        
        for r in range(self.rows):
            for c in range(self.cols):
                piece = self.game.board[r][c]
                if piece:
                    piece_img = self.pillow_images[piece]
                    board_image.paste(piece_img, (c * self.square_size, r * self.square_size), piece_img)
        try:
            board_image.save(file_path)
            messagebox.showinfo("Éxito", f"La posición se ha guardado en:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Error al Guardar", f"No se pudo guardar la imagen.\nError: {e}")

    def toggle_mode(self): 
        self.mode = 'analysis' if self.mode == 'edit' else 'edit'
        self.update_ui_for_mode()

    def update_ui_for_mode(self):
        self.update_navigation_buttons()
        if self.mode == 'analysis':
            self.mode_button.config(text="Cambiar a Modo Edición")
            for button in self.piece_buttons.values(): 
                button.config(state=tk.DISABLED, bg=STYLE["BTN_GREY"])
            self.delete_button.config(state=tk.DISABLED, bg=STYLE["BTN_GREY"])
            self.selected_piece_from_panel = None
        else:
            self.mode_button.config(text="Cambiar a Modo Análisis")
            for piece, button in self.piece_buttons.items(): 
                button.config(state=tk.NORMAL, bg=STYLE["BOARD_DARK"])
            self.delete_button.config(state=tk.NORMAL, bg=STYLE["BTN_GREY"])
            self.selected_piece_pos = None
            self.valid_moves = []
            self.draw_board()

    def on_press(self, event):
        col, row = event.x // self.square_size, event.y // self.square_size
        
        if self.mode == 'analysis' and self.game.pending_promotion: 
            self.handle_promotion_click(event)
            return
            
        if self.mode == 'edit':
            if not self.selected_piece_from_panel: 
                return
            if self.selected_piece_from_panel == "DELETE": 
                self.game.board[row][col] = ""
            else: 
                self.game.board[row][col] = self.selected_piece_from_panel
            self.update_king_positions()
            self.draw_board()
        else:
            piece = self.game.board[row][col]
            if not self.selected_piece_pos and piece and piece[0] == self.game.turn:
                self.selected_piece_pos = (row, col)
                self.valid_moves = self.game.get_valid_moves((row, col))
                self.drag_data["piece"] = piece
                self.draw_board()
                self.drag_data["item"] = self.canvas.create_image(event.x, event.y, image=self.images[piece])

    def on_drag(self, event):
        if self.mode == 'analysis' and self.drag_data["item"]: 
            self.canvas.coords(self.drag_data["item"], event.x, event.y)

    def on_release(self, event):
        if self.mode == 'edit' or self.game.pending_promotion: 
            return
            
        col, row = event.x // self.square_size, event.y // self.square_size
        
        if self.drag_data["item"]:
            self.canvas.delete(self.drag_data["item"])
            if self.selected_piece_pos == (row, col):
                self.drag_data = {"x":0,"y":0,"item":None,"piece":None}
                self.draw_board()
                return
            if (row, col) in self.valid_moves: 
                self.game.make_move(self.selected_piece_pos, (row, col))
        elif self.selected_piece_pos:
            if (row, col) in self.valid_moves: 
                self.game.make_move(self.selected_piece_pos, (row, col))
            elif (row,col) == self.selected_piece_pos: 
                pass
            else: 
                self.selected_piece_pos = None
                self.valid_moves = []
                self.draw_board()
                return
                
        if self.game.pending_promotion: 
            self.draw_board()
        else: 
            self.selected_piece_pos = None
            self.valid_moves = []
            self.drag_data = {"x":0,"y":0,"item":None,"piece":None}
            self.draw_board()
            self.update_navigation_buttons()

    def on_board_right_click(self, event):
        if self.mode == 'edit':
            col, row = event.x // self.square_size, event.y // self.square_size
            if self.game.board[row][col] != "": 
                self.game.board[row][col] = ""
                self.update_king_positions()
                self.draw_board()

    def _draw_promotion_menu(self):
        self.promotion_options_coords = []
        pos_str, color = self.game.pending_promotion
        row, col = int(pos_str[0]), int(pos_str[1])
        opciones = ["Q", "R", "B", "N"]
        direction = 1 if color == 'w' else -1
        
        self.canvas.create_rectangle(col*self.square_size, row*self.square_size, 
                                     col*self.square_size+self.square_size, 
                                     row*self.square_size+(self.square_size*len(opciones)*direction), 
                                     fill=STYLE["PANEL_BG"], stipple="gray50", outline="white")
                                     
        for i, piece_type in enumerate(opciones):
            key = color + piece_type
            y_pos = (row + i * direction) * self.square_size
            if key in self.images: 
                self.canvas.create_image(col*self.square_size, y_pos, anchor="nw", image=self.images[key])
            coords = (col*self.square_size, y_pos, col*self.square_size+self.square_size, y_pos+self.square_size)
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
        self.selected_piece_pos = None
        self.valid_moves = []
        self.draw_board()
        self.update_navigation_buttons()

    def select_delete_tool(self):
        if self.selected_piece_from_panel and self.selected_piece_from_panel != "DELETE": 
            self.piece_buttons[self.selected_piece_from_panel].config(relief="flat", bg=STYLE["BOARD_DARK"])
        self.selected_piece_from_panel = "DELETE"
        self.delete_button.config(relief="solid", bg=STYLE["HIGHLIGHT_COLOR"])

    def select_piece_from_panel(self, piece):
        if self.selected_piece_from_panel == "DELETE": 
            self.delete_button.config(relief="flat", bg=STYLE["BTN_GREY"])
        elif self.selected_piece_from_panel: 
            self.piece_buttons[self.selected_piece_from_panel].config(relief="flat", bg=STYLE["BOARD_DARK"])
            
        self.selected_piece_from_panel = piece
        self.piece_buttons[piece].config(relief="solid", bg=STYLE["HIGHLIGHT_COLOR"])

    def go_back(self):
        if self.game.undo_last_move(): 
            self.draw_board()
            self.update_navigation_buttons()

    def go_forward(self):
        if self.game.redo_move(): 
            self.draw_board()
            self.update_navigation_buttons()

    def update_navigation_buttons(self):
        self.back_button.config(state=tk.NORMAL if self.game.state_history else tk.DISABLED)
        self.forward_button.config(state=tk.NORMAL if self.game.redo_history else tk.DISABLED)

    def update_king_positions(self):
        w_king_found, b_king_found = False, False
        for r in range(8):
            for c in range(8):
                if self.game.board[r][c] == 'wK': 
                    self.game.white_king_pos = (r, c)
                    w_king_found = True
                elif self.game.board[r][c] == 'bK': 
                    self.game.black_king_pos = (r, c)
                    b_king_found = True
                    
        if not w_king_found: self.game.white_king_pos = (None, None)
        if not b_king_found: self.game.black_king_pos = (None, None)

    def update_game_state_from_widgets(self):
        self.game.turn = self.turn_var.get()
        self.game.white_king_moved = self.game.board[7][4] != 'wK' or not self.castling_vars["K"].get()
        self.game.white_rook_h_moved = self.game.board[7][7] != 'wR' or not self.castling_vars["K"].get()
        self.game.white_rook_a_moved = self.game.board[7][0] != 'wR' or not self.castling_vars["Q"].get()
        self.game.black_king_moved = self.game.board[0][4] != 'bK' or not self.castling_vars["k"].get()
        self.game.black_rook_h_moved = self.game.board[0][7] != 'bR' or not self.castling_vars["k"].get()
        self.game.black_rook_a_moved = self.game.board[0][0] != 'bR' or not self.castling_vars["q"].get()
        self.game.en_passant_target = None
        self.game.fifty_move_rule_counter = 0

    def export_fen(self):
        self.update_game_state_from_widgets()
        fen = self.game.get_fen()
        self.root.clipboard_clear()
        self.root.clipboard_append(fen)
        messagebox.showinfo("FEN Exportado", f"FEN copiado al portapapeles:\n\n{fen}")

    def clear_board(self):
        if self.mode == 'edit': 
            self.game.board = [["" for _ in range(8)] for _ in range(8)]
            self.update_king_positions()
            self.draw_board()

    def reset_board(self):
        if self.mode == 'edit':
            self.game = Game()
            self.turn_var.set('w')
            for var in self.castling_vars.values(): 
                var.set(1)
            self.draw_board()

if __name__ == "__main__":
    root = tk.Tk()
    app = AnalysisBoardApp(root)
    root.mainloop()