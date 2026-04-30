# logica_ajedrez.py

import copy

class Game:
    def __init__(self):
        self.board = [
            ["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"],
            ["bP", "bP", "bP", "bP", "bP", "bP", "bP", "bP"],
            ["", "", "", "", "", "", "", ""],
            ["", "", "", "", "", "", "", ""],
            ["", "", "", "", "", "", "", ""],
            ["", "", "", "", "", "", "", ""],
            ["wP", "wP", "wP", "wP", "wP", "wP", "wP", "wP"],
            ["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"]
        ]
        
        self.turn = 'w'
        self.game_over = False
        self.winner = None
        self.move_log = []
        
        self.white_king_pos = (7, 4)
        self.black_king_pos = (0, 4)
        
        self.pending_promotion = None
        self.en_passant_target = None
        
        self.white_king_moved = False
        self.black_king_moved = False
        self.white_rook_a_moved = False
        self.white_rook_h_moved = False
        self.black_rook_a_moved = False
        self.black_rook_h_moved = False
        
        self.fifty_move_rule_counter = 0
        self.board_history = [self.board_to_string()]
        self.state_history = []
        self.redo_history = []

    def move_piece(self, start_pos, end_pos):
        piece = self.board[start_pos[0]][start_pos[1]]
        if not piece or piece[0] != self.turn: 
            return False
        if end_pos not in self.get_valid_moves(start_pos): 
            return False
            
        self.make_move(start_pos, end_pos)
        return True

    def make_move(self, start_pos, end_pos):
        self.state_history.append(copy.deepcopy(self.__dict__))
        self.redo_history = []
        
        row_s, col_s = start_pos
        row_e, col_e = end_pos
        piece = self.board[row_s][col_s]
        
        is_pawn_move = piece[1] == 'P'
        is_capture = self.board[row_e][col_e] != ""
        
        self.board[row_e][col_e] = piece
        self.board[row_s][col_s] = ""
        self.move_log.append(((row_s, col_s), (row_e, col_e)))

        if is_pawn_move and end_pos == self.en_passant_target:
            if self.turn == 'w': 
                self.board[row_e + 1][col_e] = ""
            else: 
                self.board[row_e - 1][col_e] = ""

        if is_pawn_move and abs(row_s - row_e) == 2: 
            self.en_passant_target = ((row_s + row_e) // 2, col_s)
        else: 
            self.en_passant_target = None
        
        if piece == "wK": 
            self.white_king_pos = (row_e, col_e)
            self.white_king_moved = True
        elif piece == "bK": 
            self.black_king_pos = (row_e, col_e)
            self.black_king_moved = True
        elif piece == "wR":
            if col_s == 0: self.white_rook_a_moved = True
            if col_s == 7: self.white_rook_h_moved = True
        elif piece == "bR":
            if col_s == 0: self.black_rook_a_moved = True
            if col_s == 7: self.black_rook_h_moved = True
        
        if piece == "wK" and col_s == 4 and col_e == 6: 
            self.board[7][5], self.board[7][7] = "wR", ""
        elif piece == "wK" and col_s == 4 and col_e == 2: 
            self.board[7][3], self.board[7][0] = "wR", ""
        elif piece == "bK" and col_s == 4 and col_e == 6: 
            self.board[0][5], self.board[0][7] = "bR", ""
        elif piece == "bK" and col_s == 4 and col_e == 2: 
            self.board[0][3], self.board[0][0] = "bR", ""

        if is_pawn_move or is_capture: 
            self.fifty_move_rule_counter = 0
            self.board_history = [self.board_to_string()]
        else: 
            self.fifty_move_rule_counter += 1
            self.board_history.append(self.board_to_string())

        if piece == 'wP' and row_e == 0:
            self.pending_promotion = (str(row_e) + str(col_e), 'w')
        elif piece == 'bP' and row_e == 7:
            self.pending_promotion = (str(row_e) + str(col_e), 'b')
        else:
            self.switch_turn()
            self.check_game_over()

    def promote_pawn(self, pos, piece_type):
        row, col = int(pos[0]), int(pos[1])
        color = self.board[row][col][0]
        self.board[row][col] = color + piece_type
        self.pending_promotion = None
        self.switch_turn()
        self.check_game_over()

    def undo_last_move(self):
        if not self.state_history: 
            return False
        self.redo_history.append(copy.deepcopy(self.__dict__))
        previous_state = self.state_history.pop()
        self.__dict__.clear()
        self.__dict__.update(previous_state)
        return True

    def redo_move(self):
        if not self.redo_history: 
            return False
        self.state_history.append(copy.deepcopy(self.__dict__))
        next_state = self.redo_history.pop()
        self.__dict__.clear()
        self.__dict__.update(next_state)
        return True

    def set_fen(self, fen_string):
        self.__init__() 
        parts = fen_string.split()
        board_rows = parts[0].split('/')
        new_board = []
        
        for r_idx, row_str in enumerate(board_rows):
            new_row = []
            for char in row_str:
                if char.isdigit(): 
                    new_row.extend([""] * int(char))
                else: 
                    new_row.append(('w' if char.isupper() else 'b') + char.upper())
            new_board.append(new_row)
            
        self.board = new_board
        self.update_king_positions()
        self.turn = parts[1]
        castling_rights = parts[2]
        
        self.white_king_moved = 'K' not in castling_rights and 'Q' not in castling_rights
        self.white_rook_h_moved = 'K' not in castling_rights
        self.white_rook_a_moved = 'Q' not in castling_rights
        self.black_king_moved = 'k' not in castling_rights and 'q' not in castling_rights
        self.black_rook_h_moved = 'k' not in castling_rights
        self.black_rook_a_moved = 'q' not in castling_rights
        
        if parts[3] != '-': 
            col = ord(parts[3][0]) - ord('a')
            row = 8 - int(parts[3][1])
            self.en_passant_target = (row, col)
            
        self.fifty_move_rule_counter = int(parts[4])

    def update_king_positions(self):
        w_king_found, b_king_found = False, False
        for r in range(8):
            for c in range(8):
                if self.board[r][c] == 'wK': 
                    self.white_king_pos = (r, c)
                    w_king_found = True
                elif self.board[r][c] == 'bK': 
                    self.black_king_pos = (r, c)
                    b_king_found = True
                    
        if not w_king_found: self.white_king_pos = (None, None)
        if not b_king_found: self.black_king_pos = (None, None)

    def board_to_string(self): 
        return "".join(["".join(row) for row in self.board])
        
    def switch_turn(self): 
        self.turn = 'b' if self.turn == 'w' else 'w'

    def get_valid_moves(self, pos):
        row, col = pos
        piece = self.board[row][col]
        moves = self.get_all_possible_moves(pos)
        valid_moves = []
        
        for move in moves:
            temp_board = [r[:] for r in self.board]
            king_pos_after_move = self.white_king_pos if self.turn == 'w' else self.black_king_pos
            moved_piece = temp_board[row][col]
            temp_board[move[0]][move[1]] = moved_piece
            temp_board[row][col] = ""
            
            if piece[1] == 'K': 
                king_pos_after_move = move
                
            if piece[1] == 'K' and abs(col - move[1]) == 2:
                if move == (7, 6): temp_board[7][5], temp_board[7][7] = "wR", ""
                elif move == (7, 2): temp_board[7][3], temp_board[7][0] = "wR", ""
                elif move == (0, 6): temp_board[0][5], temp_board[0][7] = "bR", ""
                elif move == (0, 2): temp_board[0][3], temp_board[0][0] = "bR", ""
                
            if not self.is_king_in_check(temp_board, self.turn, king_pos_after_move): 
                valid_moves.append(move)
                
        return valid_moves

    def get_all_possible_moves(self, pos):
        row, col = pos
        piece = self.board[row][col]
        moves = []
        color = piece[0]
        
        if 'P' in piece:
            direction = -1 if color == 'w' else 1
            start_row = 6 if color == 'w' else 1
            
            if 0 <= row + direction < 8 and not self.board[row + direction][col]: 
                moves.append((row + direction, col))
            if row == start_row and not self.board[row + 2 * direction][col] and not self.board[row + direction][col]: 
                moves.append((row + 2 * direction, col))
                
            for d_col in [-1, 1]:
                if 0 <= col + d_col < 8 and 0 <= row + direction < 8:
                    target = self.board[row + direction][col + d_col]
                    if target and target[0] != color: 
                        moves.append((row + direction, col + d_col))
                        
            if self.en_passant_target:
                target_row, target_col = self.en_passant_target
                if (color == 'w' and row == 3) or (color == 'b' and row == 4):
                    if target_row == row + direction and abs(col - target_col) == 1: 
                        moves.append(self.en_passant_target)
                        
        if 'R' in piece or 'Q' in piece:
            for dr, dc in [(1,0), (-1,0), (0,1), (0,-1)]:
                for i in range(1, 8):
                    nr, nc = row + i*dr, col + i*dc
                    if not (0 <= nr < 8 and 0 <= nc < 8): break
                    if self.board[nr][nc]:
                        if self.board[nr][nc][0] != color: 
                            moves.append((nr, nc))
                        break
                    moves.append((nr, nc))
                    
        if 'B' in piece or 'Q' in piece:
            for dr, dc in [(1,1), (1,-1), (-1,1), (-1,-1)]:
                for i in range(1, 8):
                    nr, nc = row + i*dr, col + i*dc
                    if not (0 <= nr < 8 and 0 <= nc < 8): break
                    if self.board[nr][nc]:
                        if self.board[nr][nc][0] != color: 
                            moves.append((nr, nc))
                        break
                    moves.append((nr, nc))
                    
        if 'N' in piece:
            for dr, dc in [(2,1), (2,-1), (-2,1), (-2,-1), (1,2), (1,-2), (-1,2), (-1,-2)]:
                nr, nc = row + dr, col + dc
                if 0 <= nr < 8 and 0 <= nc < 8 and (not self.board[nr][nc] or self.board[nr][nc][0] != color): 
                    moves.append((nr, nc))
                    
        if 'K' in piece:
            for dr in range(-1, 2):
                for dc in range(-1, 2):
                    if dr == 0 and dc == 0: continue
                    nr, nc = row + dr, col + dc
                    if 0 <= nr < 8 and 0 <= nc < 8 and (not self.board[nr][nc] or self.board[nr][nc][0] != color): 
                        moves.append((nr, nc))
                        
            king_moved = self.white_king_moved if color == 'w' else self.black_king_moved
            if not king_moved and not self.is_king_in_check(self.board, color):
                if color == 'w':
                    if not self.white_rook_h_moved and self.board[7][5] == "" and self.board[7][6] == "" and not self.is_square_attacked(7,5,'b') and not self.is_square_attacked(7,6,'b'): 
                        moves.append((7,6))
                    if not self.white_rook_a_moved and self.board[7][1] == "" and self.board[7][2] == "" and self.board[7][3] == "" and not self.is_square_attacked(7,2,'b') and not self.is_square_attacked(7,3,'b'): 
                        moves.append((7,2))
                else:
                    if not self.black_rook_h_moved and self.board[0][5] == "" and self.board[0][6] == "" and not self.is_square_attacked(0,5,'w') and not self.is_square_attacked(0,6,'w'): 
                        moves.append((0,6))
                    if not self.black_rook_a_moved and self.board[0][1] == "" and self.board[0][2] == "" and self.board[0][3] == "" and not self.is_square_attacked(0,2,'w') and not self.is_square_attacked(0,3,'w'): 
                        moves.append((0,2))
                        
        return moves

    def is_king_in_check(self, board, color, king_pos=None):
        if king_pos is None: 
            king_pos = self.white_king_pos if color == 'w' else self.black_king_pos
        return self.is_square_attacked(king_pos[0], king_pos[1], 'b' if color == 'w' else 'w', board)

    def is_square_attacked(self, row, col, attacker_color, board=None):
        if board is None: 
            board = self.board
        for r in range(8):
            for c in range(8):
                piece = board[r][c]
                if piece and piece[0] == attacker_color and (row, col) in self.get_all_possible_moves_for_attack_check((r,c), piece, board): 
                    return True
        return False

    def get_all_possible_moves_for_attack_check(self, pos, piece, board):
        row, col = pos
        moves = []
        color = piece[0]
        
        if 'P' in piece:
            direction = -1 if color == 'w' else 1
            for d_col in [-1, 1]:
                if 0 <= col + d_col < 8 and 0 <= row + direction < 8: 
                    moves.append((row + direction, col + d_col))
            return moves
            
        if 'R' in piece or 'Q' in piece:
            for dr, dc in [(1,0), (-1,0), (0,1), (0,-1)]:
                for i in range(1, 8):
                    nr, nc = row + i*dr, col + i*dc
                    if not (0 <= nr < 8 and 0 <= nc < 8): break
                    moves.append((nr, nc))
                    if board[nr][nc]: break
                    
        if 'B' in piece or 'Q' in piece:
            for dr, dc in [(1,1), (1,-1), (-1,1), (-1,-1)]:
                for i in range(1, 8):
                    nr, nc = row + i*dr, col + i*dc
                    if not (0 <= nr < 8 and 0 <= nc < 8): break
                    moves.append((nr, nc))
                    if board[nr][nc]: break
                    
        if 'N' in piece:
            for dr, dc in [(2,1), (2,-1), (-2,1), (-2,-1), (1,2), (1,-2), (-1,2), (-1,-2)]:
                nr, nc = row + dr, col + dc
                if 0 <= nr < 8 and 0 <= nc < 8: 
                    moves.append((nr, nc))
                    
        if 'K' in piece:
            for dr in range(-1, 2):
                for dc in range(-1, 2):
                    if dr == 0 and dc == 0: continue
                    nr, nc = row + dr, col + dc
                    if 0 <= nr < 8 and 0 <= nc < 8: 
                        moves.append((nr, nc))
                        
        return moves

    def has_any_valid_moves(self):
        for r in range(8):
            for c in range(8):
                if self.board[r][c] and self.board[r][c][0] == self.turn and self.get_valid_moves((r,c)): 
                    return True
        return False

    def check_game_over(self):
        if not self.has_any_valid_moves():
            self.game_over = True
            king_pos = self.white_king_pos if self.turn == 'w' else self.black_king_pos
            if self.is_king_in_check(self.board, self.turn, king_pos): 
                self.winner = 'b' if self.turn == 'w' else 'w'
            else: 
                self.winner = "Stalemate"
        elif self.fifty_move_rule_counter >= 100: 
            self.game_over = True
            self.winner = "Draw"
        elif self.board_history.count(self.board_to_string()) >= 3: 
            self.game_over = True
            self.winner = "Draw"
        elif self.is_insufficient_material(): 
            self.game_over = True
            self.winner = "Draw Insufficient Material"

    def is_insufficient_material(self):
        pieces = [p for row in self.board for p in row if p]
        if len(pieces) <= 3 and any(p[1] in 'BN' for p in pieces): 
            return True
        if len(pieces) == 4:
            w_bishops = [p for p in pieces if p == 'wB']
            b_bishops = [p for p in pieces if p == 'bB']
            if len(w_bishops) == 1 and len(b_bishops) == 1:
                w_pos = self.find_piece('wB')
                b_pos = self.find_piece('bB')
                if (w_pos[0] + w_pos[1]) % 2 == (b_pos[0] + b_pos[1]) % 2: 
                    return True
        return False

    def find_piece(self, piece_to_find):
        for r in range(8):
            for c in range(8):
                if self.board[r][c] == piece_to_find: 
                    return (r, c)
        return (None, None)

    def get_fen(self):
        fen = ""
        for r in range(8):
            empty = 0
            for c in range(8):
                piece = self.board[r][c]
                if piece == "": 
                    empty += 1
                else:
                    if empty > 0: 
                        fen += str(empty)
                        empty = 0
                    p_char = piece[1]
                    fen += p_char if piece[0] == 'w' else p_char.lower()
            if empty > 0: 
                fen += str(empty)
            if r < 7: 
                fen += "/"
                
        fen += f" {self.turn}"
        
        rights = ""
        if not self.white_king_moved and self.board[7][4] == 'wK':
            if not self.white_rook_h_moved and self.board[7][7] == 'wR': rights += "K"
            if not self.white_rook_a_moved and self.board[7][0] == 'wR': rights += "Q"
        if not self.black_king_moved and self.board[0][4] == 'bK':
            if not self.black_rook_h_moved and self.board[0][7] == 'bR': rights += "k"
            if not self.black_rook_a_moved and self.board[0][0] == 'bR': rights += "q"
            
        fen += f" {rights if rights else '-'}"
        
        if self.en_passant_target: 
            row, col = self.en_passant_target
            fen += f" {chr(ord('a') + col)}{8 - row}"
        else: 
            fen += " -"
            
        fen += f" {self.fifty_move_rule_counter} 1"
        return fen