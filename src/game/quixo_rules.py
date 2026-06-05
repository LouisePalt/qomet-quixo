from src.game.board import Board
from src.game.move import Move
from src.game.player import Player
from src.game.rules import Rules

class QuixoRules(Rules):
    NEUTRAL = "N"
    VALID_CELLS = {
        (0, 0), (0, 1), (0, 2), (0, 3), (0, 4),
        (1, 0), (2, 0), (3, 0),
        (4, 0), (4, 1), (4, 2), (4, 3), (4, 4),
        (1, 4), (2, 4), (3, 4)
    }

    def is_valid_move(self, board: Board, move: Move, player: Player) -> bool:
        row_s = move.row_start
        row_e = move.row_end
        col_s = move.col_start
        col_e = move.col_end

        if not board.is_valid_cell(row_s, col_s):
            return False
        #A VERIFIER MERGE CONFLICT !!!!
        if not board.is_inside(row_e, col_e):
            return False

        cell = board.get_cell(row_s, col_s)
        if cell != player.player_color and cell != self.NEUTRAL:
            return False

        # Quixo 4 joueurs : reprendre un cube DÉJÀ marqué exige que son point
        # soit orienté vers ce joueur (les cubes neutres restent libres pour tous).
        if cell == player.player_color:
            dot = board.get_dot(row_s, col_s)
            if dot is not None and dot != player.seat:
                return False

        end_is_border = (row_s == row_e and col_e in (0, 4)) or (col_s == col_e and row_e in (0, 4))
        straight_line = (row_s == row_e and col_s != col_e) or (row_s != row_e and col_s == col_e)

        return end_is_border and straight_line

    def apply_move(self, board: Board, move: Move, player: Player, players: list = None) -> bool:
        if not self.is_valid_move(board, move, player):
            return False

        row_s = move.row_start
        row_e = move.row_end
        col_s = move.col_start
        col_e = move.col_end

        # mémorise cube + point d'origine pour pouvoir annuler le coup
        move.ejected_color = board.get_cell(row_s, col_s)
        move.dot_origin = board.get_dot(row_s, col_s)
        # point orienté après ce coup : valeur choisie, sinon vers le joueur courant
        new_dot = move.dot_seat if move.dot_seat is not None else player.seat

        if row_s == row_e:
            i = 0
            if col_e > col_s:
                while col_s + i + 1 <= col_e:
                    board.set_cell(row_s, col_s + i, board.get_cell(row_s, col_s + i + 1))
                    board.set_dot(row_s, col_s + i, board.get_dot(row_s, col_s + i + 1))
                    i += 1
            else:
                while col_s - i - 1 >= col_e:
                    board.set_cell(row_s, col_s - i, board.get_cell(row_s, col_s - i - 1))
                    board.set_dot(row_s, col_s - i, board.get_dot(row_s, col_s - i - 1))
                    i += 1
        else:
            i = 0
            if row_e > row_s:
                while row_s + i + 1 <= row_e:
                    board.set_cell(row_s + i, col_s, board.get_cell(row_s + i + 1, col_s))
                    board.set_dot(row_s + i, col_s, board.get_dot(row_s + i + 1, col_s))
                    i += 1
            else:
                while row_s - i - 1 >= row_e:
                    board.set_cell(row_s - i, col_s, board.get_cell(row_s - i - 1, col_s))
                    board.set_dot(row_s - i, col_s, board.get_dot(row_s - i - 1, col_s))
                    i += 1

        board.set_cell(row_e, col_e, player.player_color)
        board.set_dot(row_e, col_e, new_dot)

        return True

    def undo_move(self, board: Board, move: Move, player: Player, players: list = None) -> bool:
        row_s = move.row_start
        row_e = move.row_end
        col_s = move.col_start
        col_e = move.col_end

        # garde structurelle uniquement : après le coup le contenu des cases a changé,
        # on ne peut donc pas réutiliser is_valid_move (qui teste la couleur de départ).
        if not board.is_valid_cell(row_s, col_s) or not board.is_inside(row_e, col_e):
            return False
        if not ((row_s == row_e and col_s != col_e) or (row_s != row_e and col_s == col_e)):
            return False

        # on restaure la case d'origine avec la couleur ET le point du cube réellement pris
        restored = move.ejected_color if move.ejected_color is not None else player.player_color

        if row_s == row_e:
            i = 0
            if col_e > col_s:
                while col_e - i - 1 >= col_s:
                    board.set_cell(row_s, col_e - i, board.get_cell(row_s, col_e - i - 1))
                    board.set_dot(row_s, col_e - i, board.get_dot(row_s, col_e - i - 1))
                    i += 1
            else:
                while col_e + i + 1 <= col_s:
                    board.set_cell(row_s, col_e + i, board.get_cell(row_s, col_e + i + 1))
                    board.set_dot(row_s, col_e + i, board.get_dot(row_s, col_e + i + 1))
                    i += 1
        else:
            i = 0
            if row_e > row_s:
                while row_e - i - 1 >= row_s:
                    board.set_cell(row_e - i, col_s, board.get_cell(row_e - i - 1, col_s))
                    board.set_dot(row_e - i, col_s, board.get_dot(row_e - i - 1, col_s))
                    i += 1
            else:
                while row_e + i + 1 <= row_s:
                    board.set_cell(row_e + i, col_s, board.get_cell(row_e + i + 1, col_s))
                    board.set_dot(row_e + i, col_s, board.get_dot(row_e + i + 1, col_s))
                    i += 1

        board.set_cell(row_s, col_s, restored)
        board.set_dot(row_s, col_s, move.dot_origin)
        return True

    def get_valid_moves(self, board: Board, player: Player) -> list[Move]:
        valid_moves = []
        # orientations possibles du point : vers soi, et vers le coéquipier en
        # Quixo 4 joueurs. L'IA reçoit ainsi les deux variantes d'un même coup
        # et choisit tactiquement la meilleure via son moteur de recherche.
        dot_seats = [player.seat]
        if player.teammate_seat is not None:
            dot_seats.append(player.teammate_seat)

        def add_variants(row_e: int, col_e: int) -> None:
            if not self.is_valid_move(board, Move(row_s, col_s, row_e, col_e), player):
                return
            for seat in dot_seats:
                move = Move(row_s, col_s, row_e, col_e)
                move.dot_seat = seat
                valid_moves.append(move)

        for (row_s, col_s) in board.valid_cells:
            cell = board.get_cell(row_s, col_s)
            if cell == player.player_color or cell == self.NEUTRAL:
                for col_e in range(board.size):
                    if col_e != col_s:
                        add_variants(row_s, col_e)
                for row_e in range(board.size):
                    if row_e != row_s:
                        add_variants(row_e, col_s)
        return valid_moves

    def _check_line(self, board, row, col, d_row, d_col, color) -> bool:
        for i in range(1, board.size):
            if (not board.is_inside(row + d_row * i, col + d_col * i) or
                    board.get_cell(row + d_row * i, col + d_col * i) != color):
                return False
        return True

    def get_winner(self, board: Board, last_player_color: str) -> str | None:
        fill_line_player = False
        fill_line_opponent = False
        color_opponent = ''
        lines = [
            (0, 0, 0, 1), (1, 0, 0, 1), (2, 0, 0, 1), (3, 0, 0, 1), (4, 0, 0, 1),
            (0, 0, 1, 0), (0, 1, 1, 0), (0, 2, 1, 0), (0, 3, 1, 0), (0, 4, 1, 0),
            (0, 0, 1, 1), (0, 4, 1, -1)
        ]
        for (row, col, d_row, d_col) in lines:
            color = board.get_cell(row, col)
            if color != self.NEUTRAL:
                if self._check_line(board, row, col, d_row, d_col, color):
                    if color == last_player_color:
                        fill_line_player = True
                    else:
                        color_opponent = color
                        fill_line_opponent = True
        if fill_line_player and not fill_line_opponent:
            return last_player_color
        elif fill_line_opponent:
            return color_opponent
        return None
