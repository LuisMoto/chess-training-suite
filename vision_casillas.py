# vision_casillas.py 

import tkinter as tk
import random

from style import STYLE, create_styled_button

SQUARE_SIZE = 80
ROWS, COLS = 8, 8
PANEL_WIDTH = 320

class SquareVisionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Entrenador de Visión de Casillas")
        self.root.configure(bg=STYLE["BG_COLOR"])

        self.target_square = None
        self.points = 0
        self.running = False
        self.time_left = 60
        self.is_board_flipped = False
        
        self.final_text_id = None
        self.highlight_id = None
        self.target_text_id = None
        self.after_id = None

        self._create_widgets()
        self.draw_board()

    def _create_widgets(self):
        main_frame = tk.Frame(self.root, bg=STYLE["BG_COLOR"])
        main_frame.pack(padx=10, pady=10)

        self.canvas = tk.Canvas(main_frame, width=SQUARE_SIZE * COLS, height=SQUARE_SIZE * ROWS, 
                                bg=STYLE["BG_COLOR"], highlightthickness=0)
        self.canvas.pack(side=tk.LEFT, padx=(0, 10))
        self.canvas.bind("<Button-1>", self._click_handler)

        panel_frame = tk.Frame(main_frame, bg=STYLE["PANEL_BG"], width=PANEL_WIDTH, height=SQUARE_SIZE * ROWS)
        panel_frame.pack(side=tk.LEFT, fill='y')
        panel_frame.pack_propagate(False)
        
        time_frame = tk.LabelFrame(panel_frame, text="Tiempo", bg=STYLE["PANEL_BG"], fg=STYLE["FG_COLOR"], 
                                   font=STYLE["FONT_NORMAL_BOLD"], padx=10, pady=10)
        time_frame.pack(pady=(20, 10), padx=10, fill='x')
        
        self.timer_label = tk.Label(time_frame, text="Tiempo: 60s", font=STYLE["FONT_LARGE"], 
                                    fg=STYLE["FG_COLOR"], bg=STYLE["PANEL_BG"])
        self.timer_label.pack()

        self.time_selector = tk.Spinbox(time_frame, from_=10, to=120, increment=5, width=5, font=STYLE["FONT_NORMAL"])
        self.time_selector.pack(pady=10)
        self.time_selector.delete(0, "end")
        self.time_selector.insert(0, "60")

        score_frame = tk.LabelFrame(panel_frame, text="Puntuación", bg=STYLE["PANEL_BG"], fg=STYLE["FG_COLOR"], 
                                    font=STYLE["FONT_NORMAL_BOLD"], padx=10, pady=10)
        score_frame.pack(pady=10, padx=10, fill='x')

        self.result_label = tk.Label(score_frame, text="", font=STYLE["FONT_LARGE"], bg=STYLE["PANEL_BG"])
        self.result_label.pack()

        self.points_label = tk.Label(score_frame, text="Puntos: 0", font=STYLE["FONT_LARGE"], 
                                     fg=STYLE["FG_COLOR"], bg=STYLE["PANEL_BG"])
        self.points_label.pack()
        
        action_frame = tk.LabelFrame(panel_frame, text="Acciones", bg=STYLE["PANEL_BG"], fg=STYLE["FG_COLOR"], 
                                     font=STYLE["FONT_NORMAL_BOLD"], padx=10, pady=10)
        action_frame.pack(pady=10, padx=10, fill='x')
        
        self.start_btn = create_styled_button(action_frame, "Start", self.start_game, 
                                              bg_color=STYLE["BTN_GREEN"], hover_color=STYLE["BTN_GREEN_HOVER"])
        self.start_btn.pack(fill='x', pady=5)
        
        self.reset_btn = create_styled_button(action_frame, "Reset", self.reset_game, 
                                              bg_color=STYLE["BTN_GREY"], hover_color=STYLE["BTN_GREY_HOVER"])
        self.reset_btn.pack(fill='x', pady=5)
        
        self.flip_btn = create_styled_button(action_frame, "Ver como Negras", self.toggle_flip, 
                                             bg_color=STYLE["BTN_BLUE"], hover_color=STYLE["BTN_BLUE_HOVER"])
        self.flip_btn.pack(fill='x', pady=5)

    def draw_board(self):
        self.canvas.delete("board_item")
        for i in range(ROWS):
            for j in range(COLS):
                row_to_draw = 7 - i if self.is_board_flipped else i
                col_to_draw = 7 - j if self.is_board_flipped else j
                
                x0, y0 = col_to_draw * SQUARE_SIZE, row_to_draw * SQUARE_SIZE
                color = STYLE["BOARD_LIGHT"] if (i + j) % 2 == 0 else STYLE["BOARD_DARK"]
                self.canvas.create_rectangle(x0, y0, x0 + SQUARE_SIZE, y0 + SQUARE_SIZE, 
                                             fill=color, outline=color, tags="board_item")
    
    def _coords_to_algebraic(self, row, col):
        return chr(ord('a') + col) + str(8 - row)

    def _click_handler(self, event):
        if not self.running: 
            return
            
        col, row = event.x // SQUARE_SIZE, event.y // SQUARE_SIZE
        if self.is_board_flipped: 
            row, col = 7 - row, 7 - col
            
        clicked_square = self._coords_to_algebraic(row, col)

        if self.highlight_id: 
            self.canvas.delete(self.highlight_id)
            
        x0 = (event.x // SQUARE_SIZE) * SQUARE_SIZE
        y0 = (event.y // SQUARE_SIZE) * SQUARE_SIZE
        
        if clicked_square == self.target_square:
            self.result_label.config(text="✔ Correcto", fg=STYLE["CORRECT_COLOR"])
            self.points += 1
            self.points_label.config(text=f"Puntos: {self.points}")
            self.highlight_id = self.canvas.create_rectangle(x0, y0, x0 + SQUARE_SIZE, y0 + SQUARE_SIZE, 
                                                             outline=STYLE["CORRECT_COLOR"], width=5)
            self.new_target()
        else:
            self.result_label.config(text="✘ Incorrecto", fg=STYLE["INCORRECT_COLOR"])
            self.highlight_id = self.canvas.create_rectangle(x0, y0, x0 + SQUARE_SIZE, y0 + SQUARE_SIZE, 
                                                             outline=STYLE["INCORRECT_COLOR"], width=5)

    def new_target(self):
        row, col = random.randint(0, 7), random.randint(0, 7)
        self.target_square = self._coords_to_algebraic(row, col)
        
        if self.target_text_id: 
            self.canvas.delete(self.target_text_id)
            
        self.target_text_id = self.canvas.create_text(SQUARE_SIZE*COLS/2, SQUARE_SIZE*ROWS/2, 
                                                      text=self.target_square, font=STYLE["FONT_TARGET"], 
                                                      fill=STYLE["FG_COLOR"])

    def countdown(self):
        if self.running and self.time_left > 0:
            self.time_left -= 1
            self.timer_label.config(text=f"Tiempo: {self.time_left}s")
            self.after_id = self.root.after(1000, self.countdown)
        elif self.time_left == 0:
            self.running = False
            self.result_label.config(text="⏰ Tiempo", fg=STYLE["FG_COLOR"])
            
            if self.target_text_id: self.canvas.delete(self.target_text_id)
            if self.highlight_id: self.canvas.delete(self.highlight_id)
            
            self.final_text_id = self.canvas.create_text(SQUARE_SIZE*COLS/2, SQUARE_SIZE*ROWS/2, 
                                                         text=f"Puntaje: {self.points}", 
                                                         font=("Segoe UI", 32, "bold"), fill=STYLE["FG_COLOR"])

    def start_game(self):
        self.running = True
        self.time_left = int(self.time_selector.get())
        self.points = 0
        
        self.points_label.config(text=f"Puntos: {self.points}")
        self.timer_label.config(text=f"Tiempo: {self.time_left}s")
        self.result_label.config(text="")
        
        if self.final_text_id: self.canvas.delete(self.final_text_id)
        if self.highlight_id: self.canvas.delete(self.highlight_id)
        
        self.highlight_id = None
        self.new_target()
        self.countdown()

    def reset_game(self):
        if self.after_id: 
            self.root.after_cancel(self.after_id)
            self.after_id = None
            
        self.running = False
        self.time_left = int(self.time_selector.get())
        self.points = 0
        
        self.points_label.config(text=f"Puntos: {self.points}")
        self.timer_label.config(text=f"Tiempo: {self.time_left}s")
        self.result_label.config(text="")
        
        self.draw_board()
        
        if self.final_text_id: self.canvas.delete(self.final_text_id)
        if self.highlight_id: self.canvas.delete(self.highlight_id)
        if self.target_text_id: self.canvas.delete(self.target_text_id)
        
        self.final_text_id = None
        self.highlight_id = None
        self.target_text_id = None
        
    def toggle_flip(self):
        self.is_board_flipped = not self.is_board_flipped
        self.flip_btn.config(text="Ver como Blancas" if self.is_board_flipped else "Ver como Negras")
        self.draw_board()
        
        if self.running and self.target_square:
            self.new_target()

if __name__ == "__main__":
    root = tk.Tk()
    app = SquareVisionApp(root)
    root.mainloop()