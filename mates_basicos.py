import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os
import copy
import random
from stockfish import Stockfish
from style import STYLE
from config import STOCKFISH_PATH, IMAGES_DIR

SQUARE_SIZE = 80
ROWS, COLS = 8, 8
PANEL_WIDTH = 320

TRAINING_SCENARIOS = {
    "Rey y Dama vs. Rey": ['wK', 'wQ', 'bK'],
    "Dos Torres vs. Rey": ['wK', 'wR', 'wR', 'bK'],
    "Torre vs. Rey": ['wK', 'wR', 'bK'],
    "Dos Alfiles vs. Rey": ['wK', 'wB', 'wB', 'bK'],
    "Alfil y Caballo vs. Rey": "8/k7/8/8/8/4K3/1NB5/8 w - - 0 1"
}

class Game:
    def __init__(self):
        self.board = [[]]
        self.turn = "w"
        self.castling_rights = {}
        self.en_passant_square = None
        self.pending_promotion = None
        self.game_over = False
        self.winner = None
        self.halfmove_clock = 0
        self.fullmove_number = 1
        self.current_elo = 1400
        self.white_time = 15
        self.increment = 0
        self.stockfish_error = None
        
        try:
            self.stockfish = Stockfish(path=STOCKFISH_PATH)
            self.set_stockfish_elo(self.current_elo)
        except Exception as e:
            self.stockfish = None
            self.stockfish_error = str(e)
            
        self.setup_random_scenario(TRAINING_SCENARIOS["Rey y Dama vs. Rey"])

    def set_stockfish_elo(self, elo):
        self.current_elo = int(elo)
        if self.stockfish: 
            self.stockfish.set_elo_rating(int(elo))

    def setup_random_scenario(self, pieces):
        fen = self._generate_random_fen(pieces)
        self.load_from_fen(fen)

    def _generate_random_fen(self, pieces):
        attempts = 0
        while attempts < 1000:
            attempts += 1
            board = [["" for _ in range(COLS)] for _ in range(ROWS)]
            all_squares = [(r, c) for r in range(ROWS) for c in range(COLS)]
            chosen_squares = random.sample(all_squares, len(pieces))
            piece_positions = {piece + str(i): pos for i, (piece, pos) in enumerate(zip(pieces, chosen_squares))}
            
            for piece, pos in zip(pieces, chosen_squares): 
                board[pos[0]][pos[1]] = piece
                
            wK_pos = next(pos for key, pos in piece_positions.items() if 'wK' in key)
            bK_pos = next(pos for key, pos in piece_positions.items() if 'bK' in key)
            
            if max(abs(wK_pos[0] - bK_pos[0]), abs(wK_pos[1] - bK_pos[1])) <= 1: 
                continue
                
            if pieces.count('wB') == 2:
                b_positions = [pos for key, pos in piece_positions.items() if 'wB' in key]
                if ((b_positions[0][0] + b_positions[0][1]) % 2) == ((b_positions[1][0] + b_positions[1][1]) % 2): 
                    continue
                    
            if not self.is_in_check('b', board):
                return f"{self._board_to_fen_string(board)} w - - 0 1"
                
        return "4k3/8/8/8/8/3K4/B1B5/8 w - - 0 1"

    def _board_to_fen_string(self, board):
        fen_parts = []
        for r in range(ROWS):
            empty = 0
            row_str = ""
            for c in range(COLS):
                piece = board[r][c]
                if not piece: 
                    empty += 1
                else:
                    if empty > 0: 
                        row_str += str(empty)
                    empty = 0
                    row_str += piece[1] if piece[0] == 'w' else piece[1].lower()
            if empty > 0: 
                row_str += str(empty)
            fen_parts.append(row_str)
        return "/".join(fen_parts)

    def load_from_fen(self, fen):
        self.board = [["" for _ in range(COLS)] for _ in range(ROWS)]
        parts = fen.split()
        board_fen, turn, castling, en_passant = parts[:4]
        
        self.halfmove_clock = int(parts[4]) if len(parts) > 4 else 0
        self.fullmove_number = int(parts[5]) if len(parts) > 5 else 1
        
        row, col = 0, 0
        for char in board_fen:
            if char == '/': 
                row += 1
                col = 0
            elif char.isdigit(): 
                col += int(char)
            else: 
                self.board[row][col] = f"{'w' if char.isupper() else 'b'}{char.upper()}"
                col += 1
                
        self.turn = turn
        self.castling_rights = {
            'wK': 'K' in castling, 
            'wQ': 'Q' in castling, 
            'bK': 'k' in castling, 
            'bQ': 'q' in castling
        }
        self.en_passant_square = self._fen_to_coords(en_passant)
        self.game_over = False
        self.winner = None
        self.pending_promotion = None

    def make_move(self, start_pos, end_pos):
        if self.turn == 'w': 
            self.white_time += self.increment
        else: 
            self.fullmove_number += 1
            
        r0, c0 = start_pos
        r1, c1 = end_pos
        piece = self.board[r0][c0]
        captured_piece = self.board[r1][c1]
        
        self.halfmove_clock = 0 if piece[1] == 'P' or captured_piece else self.halfmove_clock + 1
        
        if piece[1] == 'P' and self.en_passant_square == end_pos: 
            self.board[r0][c1] = ""
            
        self.board[r1][c1] = piece
        self.board[r0][c0] = ""
        
        if piece[1] == 'K' and abs(c0 - c1) == 2:
            rook_c_start, rook_c_end = (7, 5) if c1 > c0 else (0, 3)
            self.board[r0][rook_c_end] = self.board[r0][rook_c_start]
            self.board[r0][rook_c_start] = ""
            
        self._update_castling_rights(piece, start_pos)
        self.pending_promotion = (r1, c1) if piece[1] == 'P' and r1 in [0, 7] else None
        self.en_passant_square = self._get_new_en_passant_square(piece, start_pos, end_pos)
        self.turn = "b" if self.turn == "w" else "w"
        
        if not self.pending_promotion: 
            self.check_for_game_end()

    def _fen_to_coords(self, fen_square):
        if fen_square == '-': return None
        return 8 - int(fen_square[1]), ord(fen_square[0]) - ord('a')

    def make_computer_move(self):
        if not self.stockfish or self.turn == 'w' or self.game_over: 
            return None
            
        self.stockfish.set_fen_position(self._board_to_fen())
        best_move_uci = self.stockfish.get_best_move()
        
        if best_move_uci:
            start_pos, end_pos = self._uci_to_coords(best_move_uci)
            self.make_move(start_pos, end_pos)
            if self.pending_promotion: 
                self.promote_pawn(self.pending_promotion, 'Q')
            return True
        return False

    def check_for_game_end(self):
        if self.is_checkmate(): 
            self.game_over = True
            self.winner = "w" if self.turn == "b" else "b"
        elif self.is_stalemate(): 
            self.game_over = True
            self.winner = "Draw Stalemate"
        elif self.halfmove_clock >= 100: 
            self.game_over = True
            self.winner = "Draw"
        elif self._is_insufficient_material(): 
            self.game_over = True
            self.winner = "Draw Insufficient Material"

    def _is_insufficient_material(self):
        pieces = [p[1] for row in self.board for p in row if p]
        if len(pieces) <= 3 and any(p in ['B', 'N'] for p in pieces): 
            return True
        if len(pieces) == 2: 
            return True
        return False

    def is_legal_move(self, start_pos, end_pos):
        piece = self.board[start_pos[0]][start_pos[1]]
        if not piece or not self._is_valid_move(piece, start_pos, end_pos, self.board, self.en_passant_square): 
            return False
            
        temp_board = copy.deepcopy(self.board)
        r0, c0 = start_pos
        r1, c1 = end_pos
        
        temp_board[r1][c1] = temp_board[r0][c0]
        temp_board[r0][c0] = ""
        
        return not self.is_in_check(piece[0], temp_board)

    def _has_legal_moves(self, color):
        for r_s in range(ROWS):
            for c_s in range(COLS):
                if self.board[r_s][c_s] and self.board[r_s][c_s][0] == color:
                    for r_e in range(ROWS):
                        for c_e in range(COLS):
                            if self.is_legal_move((r_s, c_s), (r_e, c_e)): 
                                return True
        return False

    def _is_valid_move(self, piece, start, end, board, en_passant_target):
        r0, c0 = start
        r1, c1 = end
        color, p_type = piece[0], piece[1]
        
        if board[r1][c1] and board[r1][c1][0] == color: 
            return False
            
        if p_type == 'P':
            direction, start_row = (-1, 6) if color == 'w' else (1, 1)
            if c0 == c1 and not board[r1][c1] and r1 - r0 == direction: 
                return True
            if c0 == c1 and not board[r1][c1] and r0 == start_row and r1 - r0 == 2 * direction and not board[r0 + direction][c0]: 
                return True
            if abs(c0 - c1) == 1 and r1 - r0 == direction and board[r1][c1]: 
                return True
            return (r1, c1) == en_passant_target and abs(c0 - c1) == 1 and r1 - r0 == direction
            
        if p_type in ['R', 'Q'] and (r0 == r1 or c0 == c1): 
            return self._is_path_clear(start, end, board)
        if p_type in ['B', 'Q'] and abs(r0 - r1) == abs(c0 - c1): 
            return self._is_path_clear(start, end, board)
            
        if p_type == 'K':
            if abs(r0 - r1) <= 1 and abs(c0 - c1) <= 1: 
                return True
            start_rank = 7 if color == 'w' else 0
            return r0 == start_rank and c0 == 4 and r0 == r1 and abs(c0-c1) == 2 and self._is_castling_valid(start, end, board)
            
        if p_type == 'N': 
            return (abs(r0 - r1), abs(c0 - c1)) in [(1, 2), (2, 1)]
            
        return False

    def is_in_check(self, color, board):
        king_pos = next(((r, c) for r in range(ROWS) for c in range(COLS) if board[r][c] == f"{color}K"), None)
        return self._is_square_attacked(king_pos, color, board) if king_pos else False

    def is_checkmate(self): 
        return self.is_in_check(self.turn, self.board) and not self._has_legal_moves(self.turn)
        
    def is_stalemate(self): 
        return not self.is_in_check(self.turn, self.board) and not self._has_legal_moves(self.turn)

    def promote_pawn(self, pos, new_piece_type):
        r, c = pos
        color = self.board[r][c][0]
        self.board[r][c] = color + new_piece_type
        self.pending_promotion = None
        self.check_for_game_end()

    def _is_path_clear(self, start, end, board):
        r0, c0 = start
        r1, c1 = end
        dr = (r1 > r0) - (r1 < r0)
        dc = (c1 > c0) - (c1 < c0)
        
        r, c = r0 + dr, c0 + dc
        while (r, c) != (r1, c1):
            if board[r][c]: return False
            r += dr
            c += dc
        return True

    def _is_castling_valid(self, start, end, board):
        r0, c0 = start
        _, c1 = end
        color = 'w' if r0 == 7 else 'b'
        
        if self.is_in_check(color, board): return False
        
        key = f"{color}K" if c1 > c0 else f"{color}Q"
        rook_c = 7 if c1 > c0 else 0
        
        if not self.castling_rights.get(key, False) or not self._is_path_clear((r0, c0), (r0, rook_c), board): 
            return False
            
        squares_to_check = [(r0, c0 + dc) for dc in ((1, 2) if c1 > c0 else (-1, -2))]
        return not any(self._is_square_attacked(s, color, board) for s in squares_to_check)

    def _is_square_attacked(self, pos, by_color, board):
        opponent_color = 'b' if by_color == 'w' else 'w'
        for r in range(ROWS):
            for c in range(COLS):
                piece = board[r][c]
                if piece and piece[0] == opponent_color and self._is_valid_move(piece, (r, c), pos, board, None): 
                    return True
        return False

    def _update_castling_rights(self, piece, start_pos):
        r, c = start_pos
        color, p_type = piece[0], piece[1]
        start_rank = 7 if color == 'w' else 0
        
        if p_type == 'K': 
            self.castling_rights[f'{color}K'] = False
            self.castling_rights[f'{color}Q'] = False
        elif p_type == 'R' and r == start_rank:
            if c == 0: self.castling_rights[f'{color}Q'] = False
            elif c == 7: self.castling_rights[f'{color}K'] = False

    def _get_new_en_passant_square(self, piece, start_pos, end_pos):
        if piece[1] == "P" and abs(start_pos[0] - end_pos[0]) == 2: 
            return (start_pos[0] + end_pos[0]) // 2, start_pos[1]
        return None

    def _board_to_fen(self):
        fen_board = self._board_to_fen_string(self.board)
        castling_w = ''.join(k[1] for k,v in sorted(self.castling_rights.items()) if v and k[0]=='w').upper()
        castling_b = ''.join(k[1] for k,v in sorted(self.castling_rights.items()) if v and k[0]=='b').lower()
        castling = castling_w + castling_b
        
        if self.en_passant_square:
            en_passant = f'{chr(ord("a")+self.en_passant_square[1])}{8-self.en_passant_square[0]}'
        else:
            en_passant = '-'
            
        return f"{fen_board} {self.turn} {castling or '-'} {en_passant} {self.halfmove_clock} {self.fullmove_number}"

    def _uci_to_coords(self, uci_move): 
        start = (8 - int(uci_move[1]), ord(uci_move[0]) - ord('a'))
        end = (8 - int(uci_move[3]), ord(uci_move[2]) - ord('a'))
        return start, end

class MatesApp:
    def __init__(self, root):
        self.root = root
        self.game = Game()
        self.premove = None
        
        if self.game.stockfish_error:
             messagebox.showerror("Error de Configuración", 
                                  f"Stockfish no se encontró. Verifica config.py.\nDetalle: {self.game.stockfish_error}")
             
        self.root.title("Entrenador de Mates de Ajedrez")
        self.root.configure(bg=STYLE["BG_COLOR"])
        
        self.timer_id = None
        self.timer_running = False
        self.game_ended_message_shown = False
        
        self.time_vars = {
            'min': tk.StringVar(value='0'), 
            'sec': tk.StringVar(value='15'), 
            'inc': tk.StringVar(value='0')
        }
        
        self.current_scenario_name = None
        self.selected_piece_pos = None
        self.drag_data = {"start_pos": None, "item": None, "is_dragging": False}
        
        self.create_widgets()
        self.images = self._load_piece_images()
        
        self.canvas.bind("<ButtonPress-1>", self._on_press)
        self.canvas.bind("<B1-Motion>", self._on_motion)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)
        
        self._create_panel_controls()
        self.draw_board()
        self._start_training_scenario("Rey y Dama vs. Rey", startup=True)
        self.root.update_idletasks()

    def create_widgets(self):
        main_frame = tk.Frame(self.root, bg=STYLE["BG_COLOR"])
        main_frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        self.status_label = tk.Label(main_frame, text="", fg="white", bg=STYLE["BG_COLOR"], font=("Segoe UI", 14))
        self.status_label.pack(side=tk.TOP, fill=tk.X, pady=(0, 5))
        
        content_frame = tk.Frame(main_frame, bg=STYLE["BG_COLOR"])
        content_frame.pack(side=tk.TOP, anchor='n')
        
        board_frame = tk.Frame(content_frame, bg=STYLE["BG_COLOR"])
        board_frame.pack(side=tk.LEFT, padx=(0, 10))
        
        self.canvas = tk.Canvas(board_frame, width=SQUARE_SIZE*COLS, height=SQUARE_SIZE*ROWS, 
                                bg=STYLE["BG_COLOR"], highlightthickness=0)
        self.canvas.pack()
        
        self.panel_frame = tk.Frame(content_frame, bg=STYLE["PANEL_BG"], width=PANEL_WIDTH)
        self.panel_frame.pack(side=tk.LEFT, fill=tk.Y)
        self.panel_frame.pack_propagate(False)

    def _load_piece_images(self):
        images = {}
        try:
            for piece in ['wK','wQ','wR','wB','wN','wP','bK','bQ','bR','bB','bN','bP']:
                path = IMAGES_DIR / f"{piece}.png"
                img = Image.open(path).resize((SQUARE_SIZE, SQUARE_SIZE), Image.LANCZOS)
                images[piece] = ImageTk.PhotoImage(img)
        except Exception as e:
            messagebox.showerror("Error de Imagen", f"No se pudieron cargar las imágenes en {IMAGES_DIR}.\nError: {e}")
        return images
    
    def _create_styled_button(self, parent, text, command):
        button = tk.Button(parent, text=text, command=command, bg=STYLE["BTN_BLUE"], fg=STYLE["FG_COLOR"], 
                           activebackground=STYLE["BTN_BLUE_HOVER"], activeforeground=STYLE["FG_COLOR"], 
                           font=STYLE["FONT_NORMAL_BOLD"], relief='flat', borderwidth=0, 
                           disabledforeground=STYLE["FG_COLOR"], pady=5)
        
        def on_enter(e):
            if button['state'] == tk.NORMAL: button['background'] = STYLE["BTN_BLUE_HOVER"]
        def on_leave(e):
            if button['state'] == tk.NORMAL: button['background'] = STYLE["BTN_BLUE"]
            
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)
        return button

    def draw_board(self):
        self.canvas.delete("all")
        
        for i in range(ROWS):
            for j in range(COLS):
                x0, y0 = j * SQUARE_SIZE, i * SQUARE_SIZE
                color = STYLE["BOARD_LIGHT"] if (i + j) % 2 == 0 else STYLE["BOARD_DARK"]
                self.canvas.create_rectangle(x0, y0, x0 + SQUARE_SIZE, y0 + SQUARE_SIZE, fill=color, outline=color)
                
        if self.selected_piece_pos:
            r, c = self.selected_piece_pos
            x0, y0 = c * SQUARE_SIZE, r * SQUARE_SIZE
            self.canvas.create_rectangle(x0, y0, x0 + SQUARE_SIZE, y0 + SQUARE_SIZE, fill=STYLE["HIGHLIGHT_COLOR"], stipple="gray50")

        if self.premove:
            for p in self.premove:
                r, c = p
                x0, y0 = c * SQUARE_SIZE, r * SQUARE_SIZE
                self.canvas.create_rectangle(x0, y0, x0 + SQUARE_SIZE, y0 + SQUARE_SIZE, fill="#ff4444", stipple="gray50")
            
        if self.game.is_in_check(self.game.turn, self.game.board):
            king_pos = next(((r, c) for r in range(ROWS) for c in range(COLS) if self.game.board[r][c] == f"{self.game.turn}K"), None)
            if king_pos:
                r, c = king_pos
                x0, y0 = c * SQUARE_SIZE, r * SQUARE_SIZE
                self.canvas.create_rectangle(x0, y0, x0 + SQUARE_SIZE, y0 + SQUARE_SIZE, fill=STYLE["CHECK_SQUARE_COLOR"], stipple="gray50")
                
        for i in range(ROWS):
            for j in range(COLS):
                piece = self.game.board[i][j]
                if piece and piece in self.images and not (self.drag_data["is_dragging"] and (i, j) == self.drag_data["start_pos"]):
                    self.canvas.create_image(j * SQUARE_SIZE, i * SQUARE_SIZE, anchor="nw", image=self.images[piece])
                    
        self.update_status_and_widgets()

    def _create_panel_controls(self):
        canvas = tk.Canvas(self.panel_frame, bg=STYLE["PANEL_BG"], highlightthickness=0)
        canvas.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(self.panel_frame, orient="vertical", command=canvas.yview)
        scrollbar.pack(side="right", fill="y")
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollable_frame = tk.Frame(canvas, bg=STYLE["PANEL_BG"])
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=PANEL_WIDTH-20) 

        def on_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
        scrollable_frame.bind("<Configure>", on_configure)
        
        self.root.bind_all("<MouseWheel>", lambda event: canvas.yview_scroll(int(-1*(event.delta/120)), "units"))
        
        clock_box = tk.LabelFrame(scrollable_frame, text="Tiempo Restante", bg=STYLE["PANEL_BG"], 
                                  fg=STYLE["FG_COLOR"], font=STYLE["FONT_NORMAL_BOLD"], padx=10)
        clock_box.pack(pady=(20, 10), padx=10, fill='x')
        
        self.user_clock_label = tk.Label(clock_box, text="00:00", bg=STYLE["PANEL_BG"], 
                                         fg=STYLE["FG_COLOR"], font=STYLE["FONT_MAIN_TITLE"])
        self.user_clock_label.pack(pady=10)

        scenarios_frame = tk.LabelFrame(scrollable_frame, text="Escenarios", bg=STYLE["PANEL_BG"], 
                                        fg=STYLE["FG_COLOR"], font=STYLE["FONT_NORMAL_BOLD"], padx=10, pady=10)
        scenarios_frame.pack(pady=10, padx=10, fill='x')
        
        for name in TRAINING_SCENARIOS:
            btn = self._create_styled_button(scenarios_frame, name, command=lambda s=name: self._start_training_scenario(s))
            btn.pack(fill='x', pady=2)
        
        time_frame = tk.LabelFrame(scrollable_frame, text="Controles de Tiempo", bg=STYLE["PANEL_BG"], 
                                   fg=STYLE["FG_COLOR"], font=STYLE["FONT_NORMAL_BOLD"], padx=10, pady=10)
        time_frame.pack(pady=10, padx=10, fill='x')
        
        inputs_frame = tk.Frame(time_frame, bg=STYLE["PANEL_BG"])
        inputs_frame.pack()
        
        tk.Label(inputs_frame, text="Min", bg=STYLE["PANEL_BG"], fg=STYLE["FG_COLOR"]).grid(row=0, column=0)
        tk.Label(inputs_frame, text="Sec", bg=STYLE["PANEL_BG"], fg=STYLE["FG_COLOR"]).grid(row=0, column=1)
        tk.Label(inputs_frame, text="Inc", bg=STYLE["PANEL_BG"], fg=STYLE["FG_COLOR"]).grid(row=0, column=2)
        
        tk.Spinbox(inputs_frame, from_=0, to=120, width=5, textvariable=self.time_vars['min']).grid(row=1, column=0, padx=5)
        tk.Spinbox(inputs_frame, from_=0, to=59, width=5, textvariable=self.time_vars['sec']).grid(row=1, column=1, padx=5)
        tk.Spinbox(inputs_frame, from_=0, to=60, width=5, textvariable=self.time_vars['inc']).grid(row=1, column=2, padx=5)
        
        clock_btn_frame = tk.Frame(time_frame, bg=STYLE["PANEL_BG"])
        clock_btn_frame.pack(fill='x', pady=10)
        
        self.start_button = self._create_styled_button(clock_btn_frame, "Start", self._start_button_click)
        self.start_button.pack(side='left', expand=True, padx=5)
        
        self.reset_button = self._create_styled_button(clock_btn_frame, "Reset", self._reset_button_click)
        self.reset_button.pack(side='right', expand=True, padx=5)
        self.reset_button.config(state=tk.DISABLED, bg=STYLE["BTN_GREY"])

        elo_frame = tk.LabelFrame(scrollable_frame, text="Nivel (ELO)", bg=STYLE["PANEL_BG"], 
                                  fg=STYLE["FG_COLOR"], font=STYLE["FONT_NORMAL_BOLD"], padx=10, pady=10)
        elo_frame.pack(pady=10, padx=10, fill='x')
        
        elo_slider = tk.Scale(elo_frame, from_=1350, to=2850, orient='horizontal', length=PANEL_WIDTH-60, 
                              resolution=50, command=self._on_elo_change, bg=STYLE["PANEL_BG"], fg=STYLE["FG_COLOR"], 
                              troughcolor='#555555', highlightthickness=0, relief='flat', font=STYLE["FONT_NORMAL"], 
                              activebackground=STYLE["BTN_BLUE"])
        elo_slider.set(self.game.current_elo)
        elo_slider.pack()
        
        stats_frame = tk.LabelFrame(scrollable_frame, text="Estadísticas", bg=STYLE["PANEL_BG"], 
                                    fg=STYLE["FG_COLOR"], font=STYLE["FONT_NORMAL_BOLD"], padx=10, pady=10)
        stats_frame.pack(pady=10, padx=10, fill='x')
        
        self.move_count_label = tk.Label(stats_frame, text="Movimiento: 1", bg=STYLE["PANEL_BG"], 
                                         fg=STYLE["FG_COLOR"], font=STYLE["FONT_NORMAL"])
        self.move_count_label.pack()

    def _start_training_scenario(self, scenario_name, startup=False):
        self.current_scenario_name = scenario_name
        scenario_data = TRAINING_SCENARIOS[scenario_name]
        
        if isinstance(scenario_data, str): 
            self.game.load_from_fen(scenario_data)
        elif isinstance(scenario_data, list): 
            self.game.setup_random_scenario(scenario_data)
            
        self.game_ended_message_shown = False
        self._reset_button_click()
        
        if not startup: 
            self.start_button.config(state=tk.NORMAL, bg=STYLE["BTN_BLUE"])
        self.draw_board()

    def _on_press(self, event):
        if self.game.game_over: 
            return
            
        if self.premove:
            self.premove = None
            self.draw_board()
            return
            
        col, row = event.x // SQUARE_SIZE, event.y // SQUARE_SIZE
        pos = (row, col)
        piece = self.game.board[row][col]
        
        if self.selected_piece_pos:
            self._handle_move(self.selected_piece_pos, pos)
            self.selected_piece_pos = None
            self.draw_board()
        elif piece and piece.startswith('w'):
            self.selected_piece_pos = pos
            self.drag_data["start_pos"] = pos
            self.draw_board()
        else: 
            self.selected_piece_pos = None
            self.draw_board()

    def _on_motion(self, event):
        if self.selected_piece_pos and not self.drag_data["is_dragging"]:
            self.drag_data["is_dragging"] = True
            start_pos = self.selected_piece_pos
            piece = self.game.board[start_pos[0]][start_pos[1]]
            
            if piece:
                self.selected_piece_pos = None
                self.draw_board()
                self.drag_data["item"] = self.canvas.create_image(event.x, event.y, image=self.images[piece], anchor="center")
                
        if self.drag_data["item"]: 
            self.canvas.coords(self.drag_data["item"], event.x, event.y)

    def _on_release(self, event):
        if not self.drag_data["is_dragging"]: 
            return
            
        end_col, end_row = event.x // SQUARE_SIZE, event.y // SQUARE_SIZE
        end_pos = (end_row, end_col)
        start_pos = self.drag_data["start_pos"]
        
        self._handle_move(start_pos, end_pos)
        self.canvas.delete(self.drag_data["item"])
        self.drag_data = {"start_pos": None, "item": None, "is_dragging": False}
        self.selected_piece_pos = None
        self.draw_board()

    def _handle_move(self, start_pos, end_pos):
        if self.game.turn == 'w':
            if self.game.is_legal_move(start_pos, end_pos):
                if not self.timer_running: 
                    self._start_button_click()
                self.game.make_move(start_pos, end_pos)
                if self.game.turn == 'b' and not self.game.game_over: 
                    self.root.after(100, self.trigger_computer_move)
        else:
            if start_pos != end_pos:
                self.premove = (start_pos, end_pos)

    def _on_elo_change(self, elo_value):
        if self.game: 
            self.game.set_stockfish_elo(elo_value)

    def update_status_and_widgets(self):
        self.move_count_label.config(text=f"Movimiento: {self.game.fullmove_number}")
        
        if not self.game.game_over:
            turn_text = "Blancas" if self.game.turn == 'w' else "Negras"
            check_text = "Jaque " if self.game.is_in_check(self.game.turn, self.game.board) else ""
            self.status_label.config(text=f"{check_text}Juegan las {turn_text}")
            
        if self.game.game_over and not self.game_ended_message_shown:
            title, message = "Fin del Entrenamiento", ""
            winner = self.game.winner
            
            if winner == 'w': message = "¡Jaque Mate! Has ganado."
            elif winner == 'b': message = "¡Jaque Mate! Stockfish ha ganado."
            elif "Draw" in winner: message = f"¡Tablas por {winner.split()[-1]}!"
            elif winner == "Time": message = "¡Se acabó el tiempo! El ejercicio no fue completado."
            
            if message:
                self.game_ended_message_shown = True
                self.status_label.config(text=message.split('\n')[0])
                messagebox.showinfo(title, message)
                self._start_training_scenario(self.current_scenario_name)

    def trigger_computer_move(self):
        if self.game.make_computer_move(): 
            self.draw_board()
            if self.premove:
                start_pos, end_pos = self.premove
                self.premove = None
                if self.game.is_legal_move(start_pos, end_pos):
                    self.game.make_move(start_pos, end_pos)
                    self.draw_board()
                    if self.game.turn == 'b' and not self.game.game_over:
                        self.root.after(100, self.trigger_computer_move)

    def _set_time_from_inputs(self):
        try:
            self.game.white_time = int(self.time_vars['min'].get())*60 + int(self.time_vars['sec'].get())
            self.game.increment = int(self.time_vars['inc'].get())
            return True
        except ValueError: 
            messagebox.showerror("Tiempo inválido", "Por favor, introduce números válidos.")
            return False

    def _start_button_click(self):
        if self.timer_running: return
        if self._set_time_from_inputs():
            self.timer_running = True
            self.start_button.config(state=tk.DISABLED, bg=STYLE["BTN_GREY"])
            self.reset_button.config(state=tk.NORMAL, bg=STYLE["BTN_BLUE"])
            self.update_clock()

    def _reset_button_click(self):
        if self.timer_id: 
            self.root.after_cancel(self.timer_id)
            
        self.timer_id = None
        self.timer_running = False
        self.premove = None
        self._set_time_from_inputs()
        self.update_clock_display()
        
        self.start_button.config(state=tk.NORMAL, bg=STYLE["BTN_BLUE"])
        self.reset_button.config(state=tk.DISABLED, bg=STYLE["BTN_GREY"])
        self.selected_piece_pos = None
        
        if self.game.game_over: 
            self.game.game_over = False
            self.game.winner = None
            self.update_status_and_widgets()

    def update_clock(self):
        if self.game.game_over or not self.timer_running: 
            return
            
        if self.game.turn == 'w': 
            self.game.white_time -= 1
            self.update_clock_display()
            
        if self.game.white_time < 0: 
            self.game.game_over = True
            self.game.winner = "Time"
            self.update_status_and_widgets()
            return
            
        self.timer_id = self.root.after(1000, self.update_clock)

    def update_clock_display(self):
        time_val = max(0, self.game.white_time)
        w_mins, w_secs = divmod(time_val, 60)
        self.user_clock_label.config(text=f"{w_mins:02d}:{w_secs:02d}")

if __name__ == "__main__":
    root = tk.Tk()
    app = MatesApp(root)
    root.mainloop()