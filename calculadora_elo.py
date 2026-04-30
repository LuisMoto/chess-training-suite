import customtkinter as ctk
import math
from style import STYLE

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class EloCalculatorApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Calculadora de Rating Elo")
        self.configure(fg_color=STYLE["BG_COLOR"])
        self.geometry("500x600")
        self.player_rating = 0.0
        self.entries_opponents = []
        self.result_vars = []
        self.rating_var = ctk.StringVar()
        self.k_var = ctk.StringVar(value="20")
        self.num_matches_var = ctk.StringVar(value="5")
        self.result_text = ctk.StringVar(value="")
        self.create_widgets()

    def create_widgets(self):
        frame_initial = ctk.CTkFrame(self, fg_color=STYLE["PANEL_BG"])
        frame_initial.pack(padx=20, pady=10, fill="x")
        ctk.CTkLabel(frame_initial, text="Tu rating inicial:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.entry_rating = ctk.CTkEntry(frame_initial, textvariable=self.rating_var)
        self.entry_rating.grid(row=0, column=1, padx=5, pady=5)
        ctk.CTkLabel(frame_initial, text="Factor K:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.combobox_k = ctk.CTkComboBox(frame_initial, values=["10", "20", "40"], variable=self.k_var)
        self.combobox_k.grid(row=1, column=1, padx=5, pady=5)
        ctk.CTkLabel(frame_initial, text="Número de partidas:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.combobox_num_matches = ctk.CTkComboBox(frame_initial, values=[str(i) for i in range(1, 101)], variable=self.num_matches_var)
        self.combobox_num_matches.grid(row=2, column=1, padx=5, pady=5)
        self.button_start = ctk.CTkButton(frame_initial, text="Crear torneo", command=self.start_tournament)
        self.button_start.grid(row=3, column=0, columnspan=2, pady=10)
        
        self.frame_torneo = ctk.CTkScrollableFrame(self, fg_color=STYLE["PANEL_BG"])
        self.frame_torneo.pack(padx=20, pady=10, fill="both", expand=True)
        
        self.frame_result = ctk.CTkFrame(self, fg_color=STYLE["PANEL_BG"])
        self.frame_result.pack(padx=20, pady=10, fill="x")
        self.label_output = ctk.CTkLabel(self.frame_result, textvariable=self.result_text, justify="left", font=("Arial", 14))
        self.label_output.pack(padx=5, pady=10)

    def expected_score(self, rating, opponent_rating):
        diff = max(min(opponent_rating - rating, 400), -400)
        return 1 / (1 + 10 ** (diff / 400))
    
    def calculate_dp(self, percentage_score):
        if percentage_score == 1.0:
            return 800
        elif percentage_score == 0.0:
            return -800
        else:
            return round(-400 * math.log10((1 - percentage_score) / percentage_score))

    def start_tournament(self):
        for widget in self.frame_torneo.winfo_children():
            widget.destroy()
        self.entries_opponents.clear()
        self.result_vars.clear()
        
        try:
            self.player_rating = float(self.rating_var.get())
            if self.player_rating < 1000:
                self.result_text.set("Tu rating debe ser mínimo 1000.")
                return
        except ValueError:
            self.result_text.set("Ingresa un rating inicial válido.")
            return
            
        try:
            num_matches = int(self.num_matches_var.get())
            if num_matches <= 0:
                raise ValueError
        except ValueError:
            self.result_text.set("Ingresa un número válido de partidas.")
            return
            
        ctk.CTkLabel(self.frame_torneo, text="Rating del oponente").grid(row=0, column=0, padx=5, pady=5)
        ctk.CTkLabel(self.frame_torneo, text="Resultado").grid(row=0, column=1, padx=5, pady=5)
        
        for i in range(num_matches):
            entry_opponent = ctk.CTkEntry(self.frame_torneo)
            entry_opponent.grid(row=i+1, column=0, padx=5, pady=5)
            self.entries_opponents.append(entry_opponent)
            result_var = ctk.StringVar(value="1.0")
            combobox_result = ctk.CTkComboBox(self.frame_torneo, values=["1.0", "0.5", "0.0"], variable=result_var)
            combobox_result.grid(row=i+1, column=1, padx=5, pady=5)
            self.result_vars.append(result_var)
            
        ctk.CTkButton(self.frame_torneo, text="Calcular torneo", command=self.finish_tournament).grid(
            row=num_matches+1, column=0, columnspan=2, pady=10
        )
        self.update_idletasks()

    def finish_tournament(self):
        try:
            k = int(self.k_var.get())
        except ValueError:
            self.result_text.set("Error: Ingresa un valor válido para K.")
            return
            
        total_change = 0.0
        total_score = 0.0
        sum_opponent_ratings = 0.0
        num_matches = len(self.entries_opponents)
        
        for i, entry_opponent in enumerate(self.entries_opponents):
            try:
                opponent = float(entry_opponent.get())
                if opponent < 1000:
                    self.result_text.set("El rating del oponente debe ser mínimo 1000.")
                    return
            except ValueError:
                self.result_text.set(f"Ingresa un rating válido para el oponente en la partida {i+1}.")
                return
                
            try:
                score = float(self.result_vars[i].get())
            except ValueError:
                self.result_text.set(f"Selecciona un resultado válido en la partida {i+1}.")
                return
                
            e = self.expected_score(self.player_rating, opponent)
            total_change += k * (score - e)
            total_score += score
            sum_opponent_ratings += opponent
            
        final_rating = round(self.player_rating + total_change)
        cambio_total = round(total_change)
        avg_opponent_rating = sum_opponent_ratings / num_matches if num_matches > 0 else 0
        percentage_score = total_score / num_matches if num_matches > 0 else 0
        rating_difference = self.calculate_dp(percentage_score)
        performance_rating = round(avg_opponent_rating + rating_difference)
        
        self.result_text.set(
            f"Torneo finalizado!\n"
            f"Puntuación total: {total_score} de {num_matches} ({percentage_score:.2%} de Puntuación)\n"
            f"Rating Performance: {performance_rating}\n"
            f"Tu rating inicial fue: {round(self.player_rating)}\n"
            f"Tu rating final es: {final_rating}\n"
            f"Cambio total: {cambio_total}"
        )

if __name__ == "__main__":
    app = EloCalculatorApp()
    app.mainloop()