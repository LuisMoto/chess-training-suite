# Chess Training Suite

### A Modular Desktop Platform for Structured Chess Training

![Python](https://img.shields.io/badge/Python-3.12-blue?style=for-the-badge&logo=python)
![Tkinter](https://img.shields.io/badge/Tkinter-GUI-orange?style=for-the-badge)
![Stockfish](https://img.shields.io/badge/Stockfish-Engine-red?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Portfolio-success?style=for-the-badge)

---

## Executive Summary

**Chess Training Suite** is a desktop platform designed to centralize the high-performance tools that competitive chess players often find fragmented across multiple applications.

This project consolidates tactical training, game analysis, study management, and rating projection into a unified and efficient environment. The objective is to provide a structured training workflow supported by modular software engineering principles.

### Core Functionalities

- **Analysis & Gameplay** — Native chess rule engine for move validation, board interaction, and FEN export.
- **Checkmate Trainer** — Tactical training module enhanced with Stockfish-generated defensive responses.
- **Rating Projection** — Elo-based calculator for tournament performance forecasting.
- **Square Vision Trainer** — Interactive tool for improving algebraic coordinate recognition speed.
- **Study Card Manager** — Persistent flashcard system for openings, endgames, and technical preparation.

---

## Engineering Approach

The system was designed with scalability, modularity, and resilience in mind.

- **Process Isolation** — Each module runs independently through child processes (`subprocess`), ensuring resource autonomy and launcher stability.
- **Native Domain Logic** — Core chess validation rules (checks, castling, legal moves) were implemented internally for transparency and extensibility.
- **Interoperability** — Full support for FEN notation guarantees compatibility with external engines and chess databases.

For performance calculations, the suite applies the standard Elo expected score model:

`E_A = 1 / (1 + 10^((R_B - R_A) / 400))`

---

## Tech Stack

| Category | Tools / Methods |
|---|---|
| **Core Language** | Python 3.12 |
| **User Interface** | Tkinter, CustomTkinter |
| **Process Management** | Subprocess |
| **Persistence Layer** | JSON |
| **Analysis Engine** | Stockfish |
| **Graphics Handling** | Pillow |

---

## Project Documentation

For a detailed review of the system architecture and engineering methodology:

- **[Executive & Technical Case Study (PDF)](./docs/chess_training_suite_luis_moto.pdf)**

---

## Project Architecture

```bash
G:.
|   app_principal.py
|   calculadora_elo.py
|   config.py
|   editor_posiciones.py
|   juego_principal.py
|   logica_ajedrez.py
|   mates_basicos.py
|   motor_ajedrez.py
|   style.py
|   tarjetero_ajedrez.py
|   vision_casillas.py
|   tarjetero_data.json
|
+---png_merida
|       wN.png
|       wP.png
|       ...
|
\---docs
        chess_training_suite_luis_moto.pdf