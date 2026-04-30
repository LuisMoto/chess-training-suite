import tkinter as tk
import subprocess
import sys
import traceback
from style import STYLE, create_styled_button

class MainMenuApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Suite de Entrenamiento de Ajedrez")
        self.root.configure(bg=STYLE["BG_COLOR"])
        
        window_width = 500
        window_height = 650
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        center_x = int(screen_width/2 - window_width / 2)
        center_y = int(screen_height/2 - window_height / 2)
        self.root.geometry(f'{window_width}x{window_height}+{center_x}+{center_y}')
        self.root.resizable(False, False)

        self.create_widgets()

    def open_module(self, module_name):
        try:
            subprocess.Popen([sys.executable, f"{module_name}.py"])
        except Exception as e:
            print(f"Error crítico al lanzar {module_name}:")
            traceback.print_exc()

    def create_widgets(self):
        main_frame = tk.Frame(self.root, bg=STYLE["BG_COLOR"], padx=20, pady=20)
        main_frame.pack(expand=True, fill="both")

        title_label = tk.Label(main_frame, text="Suite de Ajedrez", 
                               bg=STYLE["BG_COLOR"], fg=STYLE["FG_COLOR"], 
                               font=STYLE["FONT_MAIN_TITLE"])
        title_label.pack(pady=(0, 30))

        menu_label = tk.Label(main_frame, text="Selecciona un programa:", 
                              bg=STYLE["BG_COLOR"], fg=STYLE["FG_COLOR"], 
                              font=STYLE["FONT_SUBTITLE"])
        menu_label.pack(pady=(10, 15))

        play_button = create_styled_button(main_frame, "Jugar Partida", 
                                           lambda: self.open_module("juego_principal"))
        play_button.pack(pady=10, fill="x", ipady=10)

        analysis_button = create_styled_button(main_frame, "Tablero de Análisis", 
                                               lambda: self.open_module("editor_posiciones"))
        analysis_button.pack(pady=10, fill="x", ipady=10)

        mates_button = create_styled_button(main_frame, "Entrenador de Mates", 
                                            lambda: self.open_module("mates_basicos"))
        mates_button.pack(pady=10, fill="x", ipady=10)
        
        vision_button = create_styled_button(main_frame, "Visión de Casillas", 
                                             lambda: self.open_module("vision_casillas"))
        vision_button.pack(pady=10, fill="x", ipady=10)

        elo_calculator_button = create_styled_button(main_frame, "Calculadora Elo/Performance", 
                                                     lambda: self.open_module("calculadora_elo"))
        elo_calculator_button.pack(pady=10, fill="x", ipady=10)

        flashcard_button = create_styled_button(main_frame, "Tarjetero de Ajedrez", 
                                                lambda: self.open_module("tarjetero_ajedrez"))
        flashcard_button.pack(pady=10, fill="x", ipady=10)
        
        separator = tk.Frame(main_frame, height=2, bg=STYLE["PANEL_BG"])
        separator.pack(pady=30, fill="x")

        exit_button = tk.Button(main_frame, text="Salir", command=self.root.quit,
                                bg=STYLE["BTN_GREY"], fg=STYLE["FG_COLOR"],
                                activebackground=STYLE["BTN_GREY_HOVER"], activeforeground=STYLE["FG_COLOR"],
                                font=STYLE["FONT_NORMAL_BOLD"], relief='flat', borderwidth=0, pady=5)
        exit_button.pack(pady=10, fill="x", ipady=5)

if __name__ == "__main__":
    root = tk.Tk()
    app = MainMenuApp(root)
    root.mainloop()