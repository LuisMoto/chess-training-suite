# tarjetero_ajedrez.py

import tkinter as tk
from tkinter import messagebox, scrolledtext
from PIL import Image, ImageTk
import json
import re

from style import STYLE, create_styled_button
from config import IMAGES_DIR, DATA_FILE

SQUARE_SIZE = 60 
ROWS, COLS = 8, 8
MAX_CHAR_LIMIT = 4096

class ChessFlashcardApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Tarjetero de Ajedrez (Fichas de Estudio)")
        self.root.configure(bg=STYLE["BG_COLOR"])
        self.root.geometry("900x650") 
        self.root.minsize(900, 650) 

        self.images = {}
        self.load_images()
        
        self.cards = self.load_cards()
        self.current_card_index = 0

        self.create_widgets()
        self.show_current_card()
        
    def load_images(self):
        pieces = ['wK', 'wQ', 'wR', 'wB', 'wN', 'wP', 'bK', 'bQ', 'bR', 'bB', 'bN', 'bP']
        for piece in pieces:
            try:
                img_path = IMAGES_DIR / f"{piece}.png"
                img = Image.open(img_path).resize((SQUARE_SIZE, SQUARE_SIZE), Image.LANCZOS)
                self.images[piece] = ImageTk.PhotoImage(img)
            except FileNotFoundError:
                print(f"Advertencia: Archivo de imagen no encontrado para {piece}. Buscando en: {img_path}")
                self.images[piece] = None
                
    def create_widgets(self):
        main_frame = tk.Frame(self.root, bg=STYLE["BG_COLOR"])
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        card_frame = tk.Frame(main_frame, bg=STYLE["PANEL_BG"])
        card_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        nav_status_frame = tk.Frame(card_frame, bg=STYLE["PANEL_BG"])
        nav_status_frame.pack(pady=5, padx=10, fill="x")

        self.card_status_label = tk.Label(nav_status_frame, text="0/0", font=STYLE["FONT_NORMAL_BOLD"], 
                                          bg=STYLE["PANEL_BG"], fg=STYLE["FG_COLOR"])
        self.card_status_label.pack(side="left", padx=10)

        self.title_label = tk.Label(nav_status_frame, text="", font=STYLE["FONT_SUBTITLE"], 
                                    bg=STYLE["PANEL_BG"], fg=STYLE["FG_COLOR"], wraplength=450)
        self.title_label.pack(side="left", fill="x", expand=True)

        self.canvas = tk.Canvas(card_frame, width=COLS * SQUARE_SIZE, height=ROWS * SQUARE_SIZE, 
                                bg=STYLE["BG_COLOR"], highlightthickness=0)
        self.canvas.pack(pady=10) 
        
        nav_frame = tk.Frame(card_frame, bg=STYLE["PANEL_BG"])
        nav_frame.pack(pady=10)
        
        self.prev_button = create_styled_button(nav_frame, "← Anterior", self.prev_card, 
                                                bg_color=STYLE["BTN_GREY"], hover_color=STYLE["BTN_GREY_HOVER"])
        self.prev_button.config(width=12)
        self.prev_button.pack(side="left", padx=5)
        
        self.next_button = create_styled_button(nav_frame, "Siguiente →", self.next_card, 
                                                bg_color=STYLE["BTN_GREY"], hover_color=STYLE["BTN_GREY_HOVER"])
        self.next_button.config(width=12)
        self.next_button.pack(side="left", padx=5)

        tk.Label(card_frame, text="EXPLICACIÓN", font=STYLE["FONT_NORMAL_BOLD"], 
                 bg=STYLE["PANEL_BG"], fg=STYLE["FG_COLOR"]).pack(pady=(10, 5))
                 
        self.info_text = scrolledtext.ScrolledText(card_frame, wrap=tk.WORD, height=8, font=STYLE["FONT_NORMAL"], 
                                                   bg=STYLE["BG_COLOR"], fg=STYLE["FG_COLOR"], relief=tk.FLAT, 
                                                   insertbackground=STYLE["FG_COLOR"])
        self.info_text.pack(pady=10, padx=10, fill="x", expand=False)
        self.info_text.config(state=tk.DISABLED)

        edit_frame = tk.Frame(main_frame, bg=STYLE["PANEL_BG"], width=400)
        edit_frame.pack(side="right", fill="y", padx=(10, 0))
        edit_frame.pack_propagate(False) 

        tk.Label(edit_frame, text="CREAR / EDITAR TARJETA", font=STYLE["FONT_SUBTITLE"], 
                 bg=STYLE["PANEL_BG"], fg=STYLE["FG_COLOR"]).pack(pady=10)

        tk.Label(edit_frame, text="Título (Tema):", bg=STYLE["PANEL_BG"], fg=STYLE["FG_COLOR"], anchor="w").pack(fill="x", padx=10, pady=(5,0))
        self.title_entry = tk.Entry(edit_frame, bg=STYLE["BG_COLOR"], fg=STYLE["FG_COLOR"], 
                                    insertbackground=STYLE["FG_COLOR"], font=STYLE["FONT_NORMAL"], relief=tk.FLAT)
        self.title_entry.pack(fill="x", padx=10)

        tk.Label(edit_frame, text="Posición FEN:", bg=STYLE["PANEL_BG"], fg=STYLE["FG_COLOR"], anchor="w").pack(fill="x", padx=10, pady=(10,0))
        self.fen_entry = tk.Entry(edit_frame, bg=STYLE["BG_COLOR"], fg=STYLE["FG_COLOR"], 
                                  insertbackground=STYLE["FG_COLOR"], font=STYLE["FONT_NORMAL"], relief=tk.FLAT)
        self.fen_entry.pack(fill="x", padx=10)
        self.fen_entry.insert(0, "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1")
        
        editor_buttons_frame = tk.Frame(edit_frame, bg=STYLE["PANEL_BG"])
        editor_buttons_frame.pack(fill="x", pady=10, padx=10)

        create_styled_button(editor_buttons_frame, "Abrir Editor", self.launch_editor, 
                             bg_color=STYLE["BTN_BLUE"], hover_color=STYLE["BTN_BLUE_HOVER"]).pack(side="left", fill="x", expand=True, padx=(0, 5))
                             
        create_styled_button(editor_buttons_frame, "Cargar FEN (Portapapeles)", self.load_fen_from_clipboard, 
                             bg_color=STYLE["BTN_GREEN"], hover_color=STYLE["BTN_GREEN_HOVER"]).pack(side="left", fill="x", expand=True, padx=(5, 0))
        
        tk.Frame(edit_frame, bg=STYLE["PANEL_BG"]).pack(fill="x", pady=5)
        
        create_styled_button(edit_frame, "Limpiar Campos", self.clear_editor, 
                             bg_color=STYLE["BTN_GREY"], hover_color=STYLE["BTN_GREY_HOVER"]).pack(fill="x", padx=10)
        
        tk.Label(edit_frame, text=f"Explicación (máx. {MAX_CHAR_LIMIT // 1000}K letras):", 
                 bg=STYLE["PANEL_BG"], fg=STYLE["FG_COLOR"], anchor="w").pack(fill="x", padx=10, pady=(10,0))
                 
        self.info_edit_text = scrolledtext.ScrolledText(edit_frame, wrap=tk.WORD, height=15, font=STYLE["FONT_NORMAL"], 
                                                        bg=STYLE["BG_COLOR"], fg=STYLE["FG_COLOR"], relief=tk.FLAT, 
                                                        insertbackground=STYLE["FG_COLOR"])
        self.info_edit_text.pack(pady=5, padx=10, fill="both", expand=True)

        create_styled_button(edit_frame, "GUARDAR TARJETA", self.save_card, 
                             bg_color=STYLE["BTN_GREEN"], hover_color=STYLE["BTN_GREEN_HOVER"]).pack(fill="x", padx=10, pady=10)

    def launch_editor(self):
        """Lanza el editor instanciando su clase en un Toplevel, no como un proceso externo."""
        try:
            from editor_posiciones import AnalysisBoardApp
            
            editor_window = tk.Toplevel(self.root)
            editor_app = AnalysisBoardApp(editor_window)
            editor_window.focus_force()
            
            messagebox.showinfo("Editor Lanzado", "1. Configure la posición en el 'Tablero de Análisis'.\n2. Use 'Exportar FEN' para copiar.\n3. Vuelva aquí y haga clic en 'Cargar FEN (Portapapeles)'.", parent=self.root)
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo lanzar el editor de posiciones: {e}")

    def load_fen_from_clipboard(self):
        try:
            fen = self.root.clipboard_get().strip()
            
            if '/' not in fen or ' ' not in fen:
                 messagebox.showwarning("Formato Inválido", "El contenido del portapapeles no parece ser un FEN válido. Asegúrese de haber exportado el FEN del Editor.")
                 return

            if self.is_valid_fen_board(fen):
                self.fen_entry.delete(0, tk.END)
                self.fen_entry.insert(0, fen)
                self.draw_fen_preview()
                messagebox.showinfo("FEN Cargado", "FEN cargado exitosamente del portapapeles.")
            else:
                messagebox.showerror("FEN Inválido", "El FEN cargado no pasó la validación de tablero. Inténtelo de nuevo.")

        except tk.TclError:
            messagebox.showwarning("Portapapeles Vacío", "No se encontró ningún texto en el portapapeles. Asegúrese de copiar el FEN primero.")
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar FEN: {e}")

    def load_cards(self):
        if not DATA_FILE.exists(): 
            return []
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError): 
            return []

    def save_cards_to_file(self):
        try:
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.cards, f, indent=4, ensure_ascii=False)
        except Exception as e:
            messagebox.showerror("Error de Guardado", f"No se pudo guardar el archivo: {e}")
    
    def clear_editor(self):
        self.title_entry.delete(0, tk.END)
        self.fen_entry.delete(0, tk.END)
        self.fen_entry.insert(0, "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1")
        self.info_edit_text.delete('1.0', tk.END)
        self.draw_fen_preview() 

    def draw_fen_preview(self):
        fen = self.fen_entry.get().strip()
        if not self.is_valid_fen_board(fen):
            return
        fen_board_part = fen.split(' ')[0]
        self.draw_board_from_fen(fen_board_part)

    def save_card(self):
        title = self.title_entry.get().strip()
        fen = self.fen_entry.get().strip()
        info = self.info_edit_text.get('1.0', tk.END).strip()

        if not title: 
            messagebox.showerror("Error", "El título no puede estar vacío.")
            return
        if not fen: 
            messagebox.showerror("Error", "La posición FEN no puede estar vacía.")
            return
        if not info: 
            messagebox.showerror("Error", "La explicación no puede estar vacía.")
            return
        if len(info) > MAX_CHAR_LIMIT: 
            messagebox.showerror("Error", f"La explicación excede el límite de {MAX_CHAR_LIMIT // 1000}K caracteres.")
            return
        if not self.is_valid_fen_board(fen): 
            messagebox.showerror("Error", "El FEN es inválido o no está completo.")
            return

        new_card = {
            "title": title,
            "fen_board": fen.split(' ')[0], 
            "info": info
        }
        
        self.cards.append(new_card)
        self.save_cards_to_file()
        messagebox.showinfo("Guardado", f"Tarjeta '{title}' guardada exitosamente.")

        self.clear_editor()
        self.current_card_index = len(self.cards) - 1
        self.show_current_card()
        
    def show_current_card(self):
        if not self.cards:
            self.title_label.config(text="No hay tarjetas guardadas")
            self.card_status_label.config(text="0/0")
            
            self.info_text.config(state=tk.NORMAL)
            self.info_text.delete('1.0', tk.END)
            self.info_text.config(state=tk.DISABLED)
            
            self.canvas.delete("all")
            return

        card = self.cards[self.current_card_index]
        total_cards = len(self.cards)

        self.title_label.config(text=card["title"])
        
        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete('1.0', tk.END)
        self.info_text.insert('1.0', card["info"])
        self.info_text.config(state=tk.DISABLED)
        
        self.draw_board_from_fen(card["fen_board"])

        self.card_status_label.config(text=f"{self.current_card_index + 1}/{total_cards}")
        
        self.prev_button.config(state=tk.NORMAL if self.current_card_index > 0 else tk.DISABLED)
        self.next_button.config(state=tk.NORMAL if self.current_card_index < total_cards - 1 else tk.DISABLED)

    def next_card(self):
        if self.current_card_index < len(self.cards) - 1:
            self.current_card_index += 1
            self.show_current_card()

    def prev_card(self):
        if self.current_card_index > 0:
            self.current_card_index -= 1
            self.show_current_card()

    def draw_board_from_fen(self, fen_board_part):
        self.canvas.delete("all")
        
        light_color = STYLE["BOARD_LIGHT"]
        dark_color = STYLE["BOARD_DARK"]

        ranks = fen_board_part.split('/')
        if len(ranks) != 8: 
            return

        board_config = []
        for rank in ranks:
            row = []
            for char in rank:
                if char.isdigit(): 
                    row.extend([""] * int(char))
                else:
                    color = 'w' if char.isupper() else 'b'
                    piece_type = char.upper()
                    row.append(f"{color}{piece_type}")
            board_config.append(row)
        
        if len(board_config) != 8 or any(len(row) != 8 for row in board_config): 
            return

        for r in range(ROWS):
            for c in range(COLS):
                x1, y1 = c * SQUARE_SIZE, r * SQUARE_SIZE
                x2, y2 = x1 + SQUARE_SIZE, y1 + SQUARE_SIZE
                color = light_color if (r + c) % 2 == 0 else dark_color
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="")

                piece_name = board_config[r][c]
                if piece_name and piece_name in self.images:
                    img = self.images[piece_name]
                    self.canvas.create_image(x1 + SQUARE_SIZE // 2, y1 + SQUARE_SIZE // 2, image=img, tags=piece_name)

    def is_valid_fen_board(self, fen):
        fen_board_part = fen.split(' ')[0]
        if not re.match(r"^([rnbqkpRNBQKP1-8]+\/){7}([rnbqkpRNBQKP1-8]+)$", fen_board_part): 
            return False
        
        ranks = fen_board_part.split('/')
        if len(ranks) != 8: 
            return False

        for rank in ranks:
            rank_length = 0
            for char in rank:
                if char.isdigit(): 
                    rank_length += int(char)
                elif char.isalpha(): 
                    rank_length += 1
                else: 
                    return False
            if rank_length != 8: 
                return False
                
        return True

if __name__ == "__main__":
    root = tk.Tk()
    app = ChessFlashcardApp(root)
    root.mainloop()