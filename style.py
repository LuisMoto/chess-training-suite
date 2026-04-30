# style.py

import tkinter as tk

STYLE = {
    "BG_COLOR": "#1F1F1F",
    "PANEL_BG": "#2D2D2D",
    
    "BOARD_LIGHT": "#dee3e6",
    "BOARD_DARK": "#8ca2ad",
    
    "FG_COLOR": "#FFFFFF",
    "FONT_MAIN_TITLE": ("Segoe UI", 16, "bold"),
    "FONT_SUBTITLE": ("Segoe UI", 12, "bold"),
    "FONT_NORMAL_BOLD": ("Segoe UI", 10, "bold"),
    "FONT_NORMAL": ("Segoe UI", 9),
    "FONT_LARGE": ("Segoe UI", 16),
    "FONT_TARGET": ("Segoe UI", 48, "bold"),

    "BTN_BLUE": "#0078D7",
    "BTN_BLUE_HOVER": "#005A9E",
    "BTN_GREEN": "#4CAF50",
    "BTN_GREEN_HOVER": "#45a049",
    "BTN_GREY": "#555555",
    "BTN_GREY_HOVER": "#6a6a6a",
    
    "CORRECT_COLOR": "#4CAF50",
    "INCORRECT_COLOR": "#f44336",
    "HIGHLIGHT_COLOR": "#91bc69",
    "CHECK_SQUARE_COLOR": "#ff5f5f",
}

def create_styled_button(parent, text, command, **kwargs):
    """
    Crea un botón de Tkinter con estilos y efectos de hover predefinidos.
    Usa lambdas para optimizar los eventos de mouse.
    """
    bg_color = kwargs.pop('bg_color', STYLE["BTN_BLUE"])
    hover_color = kwargs.pop('hover_color', STYLE["BTN_BLUE_HOVER"])
    
    kwargs.setdefault('pady', 5) 
    
    button = tk.Button(
        parent, 
        text=text, 
        command=command, 
        bg=bg_color, 
        fg=STYLE["FG_COLOR"],
        activebackground=hover_color, 
        activeforeground=STYLE["FG_COLOR"],
        font=STYLE["FONT_NORMAL_BOLD"], 
        relief='flat', 
        borderwidth=0, 
        **kwargs
    )
    
    button.bind("<Enter>", lambda e: button.config(background=hover_color))
    button.bind("<Leave>", lambda e: button.config(background=bg_color))
    
    return button