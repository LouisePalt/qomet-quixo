from src.game.board import Board
from src.game.move import Move
from src.game.player import Player
from src.game.rules import Rules

class QometRules(Rules):
    EMPTY = "."
    VALID_CELLS = {
        (0, 0), (0, 3), (0, 6),
        (1, 1), (1, 3), (1, 5),
        (2, 2), (2, 3), (2, 4),
        (3, 0), (3, 1), (3, 2), (3, 3), (3, 4), (3, 5), (3, 6),
        (4, 2), (4, 3), (4, 4),
        (5, 1), (5, 3), (5, 5),
        (6, 0), (6, 3), (6, 6)
    }
    #ejection hors plateau : uniquement depuis ces cases de bordure
    EJECTION_CELLS = {
        (0, 0), (0, 3), (0, 6),
        (3, 0), (3, 6),
        (6, 0), (6, 3), (6, 6),
    }

    # Connexions physiques (rails)
    RAIL_CONNECTIONS: frozenset = frozenset({
        # rangée 0
        ((0, 0), (0, 3)), ((0, 3), (0, 6)),
        # rangée 1
        ((1, 1), (1, 3)), ((1, 3), (1, 5)),
        # rangée 2
        ((2, 2), (2, 3)), ((2, 3), (2, 4)),
        # rangée 3
        ((3, 0), (3, 1)), ((3, 1), (3, 2)), ((3, 2), (3, 3)),
        ((3, 3), (3, 4)), ((3, 4), (3, 5)), ((3, 5), (3, 6)),
        # rangée 4
        ((4, 2), (4, 3)), ((4, 3), (4, 4)),
        # rangée 5
        ((5, 1), (5, 3)), ((5, 3), (5, 5)),
        # rangée 6
        ((6, 0), (6, 3)), ((6, 3), (6, 6)),
        # colonne 0
        ((0, 0), (3, 0)), ((3, 0), (6, 0)),
        # colonne 1
        ((1, 1), (3, 1)), ((3, 1), (5, 1)),
        # colonne 3
        ((0, 3), (1, 3)), ((1, 3), (2, 3)), ((2, 3), (3, 3)),
        ((3, 3), (4, 3)), ((4, 3), (5, 3)), ((5, 3), (6, 3)),
        # colonne 5
        ((1, 5), (3, 5)), ((3, 5), (5, 5)),
        # colonne 6
        ((0, 6), (3, 6)), ((3, 6), (6, 6)),
        # bras ouest (entre colonnes 1 et 2)
        ((2, 2), (3, 2)), ((3, 2), (4, 2)),
        # bras est (entre colonnes 4 et 5)
        ((2, 4), (3, 4)), ((3, 4), (4, 4)),
        # diagonale 1
        ((0, 0), (1, 1)), ((1, 1), (2, 2)), ((2, 2), (3, 3)),
        ((3, 3), (4, 4)), ((4, 4), (5, 5)), ((5, 5), (6, 6)),
        # diagonale 2
        ((0, 6), (1, 5)), ((1, 5), (2, 4)), ((2, 4), (3, 3)),
        ((3, 3), (4, 2)), ((4, 2), (5, 1)), ((5, 1), (6, 0)),
    })

    _RAIL_NEIGHBORS: dict[tuple[int, int], frozenset[tuple[int, int]]] | None = None

    @classmethod
    def _rail_neighbors(cls) -> dict[tuple[int, int], frozenset[tuple[int, int]]]:
        if cls._RAIL_NEIGHBORS is None:
            neighbors: dict[tuple[int, int], set[tuple[int, int]]] = {
                cell: set() for cell in cls.VALID_CELLS
            }
            for cell_a, cell_b in cls.RAIL_CONNECTIONS:
                neighbors[cell_a].add(cell_b)
                neighbors[cell_b].add(cell_a)
            cls._RAIL_NEIGHBORS = {
                cell: frozenset(adj) for cell, adj in neighbors.items()
            }
        return cls._RAIL_NEIGHBORS

    @classmethod
    def are_cells_connected(cls, row_a: int, col_a: int, row_b: int, col_b: int) -> bool:
        return (row_b, col_b) in cls._rail_neighbors().get((row_a, col_a), frozenset())

    @classmethod
    def push_destination(cls, row_s: int, col_s: int, row_e: int, col_e: int) -> tuple[int, int]:
        """Prochaine case jouable sur le rail, au-delà de la case d'atterrissage (pas de case fantôme type (6,5))."""
        dr = row_e - row_s
        dc = col_e - col_s
        start = (row_s, col_s)
        for nr, nc in cls._rail_neighbors().get((row_e, col_e), ()):
            if (nr, nc) == start:
                continue
            if dr != 0 and (nr - row_e) * dr <= 0:
                continue
            if dc != 0 and (nc - col_e) * dc <= 0:
                continue
            if dr == 0 and nr != row_e:
                continue
            if dc == 0 and nc != col_e:
                continue
            return nr, nc
        length = max(abs(dr), abs(dc)) or 1
        return row_e + dr // length, col_e + dc // length

    @staticmethod
    def _player_for_color(players: list[Player], color: str) -> Player:
        for p in players:
            if p.player_color == color:
                return p
        raise ValueError(f"No player with color {color}")

    def is_valid_move(self, board: Board, move: Move, player: Player) -> bool:
        row_s: int = move.row_start
        row_e: int = move.row_end
        col_s: int = move.col_start
        col_e: int = move.col_end

        if row_s is None and col_s is None: # cas où le joueur veut déposer un pion
            if player.nb_pawn == 0: return False # cas où le joueur n'a plus de pion disponible
            if not board.is_valid_cell(row_e, col_e): return False # cas où la case d'arrivée n'existe pas
            if not board.is_empty(row_e, col_e): return False # cas où la case d'arrivée n'est pas vide

        else:
            if not board.is_valid_cell(row_s, col_s) or board.get_cell(row_s, col_s) != player.player_color: return False # cas où le joueur veut déplacer un pion qui n'est pas à lui
            if row_s == row_e and col_s == col_e:
                return (row_s, col_s) in self.EJECTION_CELLS
            if not board.is_valid_cell(row_e, col_e): return False # cas où la case d'arrivée n'existe pas
            if not self.are_cells_connected(row_s, col_s, row_e, col_e):
                return False
            if not board.is_empty(row_e, col_e): # cas où la case d'arrivée n'est pas vide
                # on ne pousse jamais sa propre étoile : on ne pousse que l'adversaire
                if board.get_cell(row_e, col_e) == player.player_color:
                    return False
                push_row, push_col = self.push_destination(row_s, col_s, row_e, col_e)
                if board.is_valid_cell(push_row, push_col):
                    # saut : la case au-delà doit être reliée par rail et vide
                    if not (self.are_cells_connected(row_e, col_e, push_row, push_col)
                            and board.is_empty(push_row, push_col)):
                        return False
                else:
                    # éjection hors plateau : autorisée uniquement depuis une case de bordure
                    if (row_e, col_e) not in self.EJECTION_CELLS:
                        return False

        return True

    def apply_move(self, board: Board, move: Move, player: Player, players: list[Player] = None) -> bool:
        if not self.is_valid_move(board, move, player): return False

        move.was_jump = False
        move.was_ejection = False
        move.was_voluntary_exit = False
        move.ejected_color = None

        row_s: int = move.row_start
        row_e: int = move.row_end
        col_s: int = move.col_start
        col_e: int = move.col_end

        # le coup est un dépot
        if row_s is None and col_s is None:
            board.set_cell(row_e, col_e, player.player_color)
            player.nb_pawn -= 1

        else:
            if row_s == row_e and col_s == col_e:
                move.was_voluntary_exit = True
                move.was_jump = False
                move.was_ejection = False
                move.ejected_color = None
                board.clear_cell(row_s, col_s)
                player.nb_pawn += 1
                return True

            pawn: str = board.get_cell(row_s, col_s)
            #le coup est un déplacement simple
            if board.is_empty(row_e, col_e):
                move.was_voluntary_exit = False
                move.was_jump = False
                move.was_ejection = False
                move.ejected_color = None
                board.set_cell(row_e, col_e, pawn)
            #le coup est un déplacement avec saut ou éjection
            else:
                move.was_voluntary_exit = False
                move.was_jump = True
                second_pawn: str = board.get_cell(row_e, col_e)
                push_row, push_col = self.push_destination(row_s, col_s, row_e, col_e)
                push_on_board = (
                    board.is_valid_cell(push_row, push_col)
                    and self.are_cells_connected(row_e, col_e, push_row, push_col)
                    and board.is_empty(push_row, push_col)
                )
                if push_on_board:
                    board.set_cell(push_row, push_col, second_pawn)
                    move.was_ejection = False
                    move.ejected_color = None
                else:
                    move.was_ejection = True
                    move.ejected_color = second_pawn
                    self._player_for_color(players, second_pawn).nb_pawn += 1
                board.set_cell(row_e, col_e, pawn)

            board.clear_cell(row_s, col_s)

        return True

    def get_winner(self, board: Board, last_player_color: str) -> str | None:
        winner: str | None = None
        square_player: bool = False
        square_opponent: bool = False
        color_opponent: str = ''
        for i in range(1, board.size+1):
            for (row, col) in board.valid_cells:
                color:str = board.get_cell(row, col)
                if color != board.empty:
                    if board.is_valid_cell(row + i, col) and board.is_valid_cell(row, col + i) and board.is_valid_cell(row + i, col + i):
                        if board.get_cell(row, col) == board.get_cell(row + i, col) and board.get_cell(row + i, col) == board.get_cell(row, col + i) and board.get_cell(row, col + i) == board.get_cell(row + i, col + i):
                            if color == last_player_color: square_player = True
                            else:
                                square_opponent = True
                                color_opponent = color

        if square_opponent: winner = color_opponent
        elif square_player: winner = last_player_color
        return winner

    def get_valid_moves(self, board: Board, player: Player) -> list[Move]:
        valid_moves = []

        if player.nb_pawn > 0:
            for (row, col) in board.valid_cells:
                move = Move(None, None, row, col)
                if self.is_valid_move(board, move, player):
                    valid_moves.append(move)

        for (row_s, col_s) in board.valid_cells:
            if board.get_cell(row_s, col_s) == player.player_color:
                if (row_s, col_s) in self.EJECTION_CELLS:
                    move = Move(row_s, col_s, row_s, col_s)
                    if self.is_valid_move(board, move, player):
                        valid_moves.append(move)
                for row_e, col_e in self._rail_neighbors().get((row_s, col_s), ()):
                    move = Move(row_s, col_s, row_e, col_e)
                    if self.is_valid_move(board, move, player):
                        valid_moves.append(move)

        return valid_moves

    def undo_move(self, board: Board, move: Move, player: Player, players: list[Player] = None) -> bool:
        row_s: int = move.row_start
        row_e: int = move.row_end
        col_s: int = move.col_start
        col_e: int = move.col_end

        # cas 1 : annulation d'un dépôt — on retire le pion et on le rend au joueur
        if row_s is None and col_s is None:
            board.clear_cell(row_e, col_e)
            player.nb_pawn += 1
            return True

        if move.was_voluntary_exit:
            board.set_cell(row_s, col_s, player.player_color)
            player.nb_pawn -= 1
            return True

        jumper: str = board.get_cell(row_e, col_e)

        # cas 2a : annulation d'une éjection — le pion repoussé hors plateau revient sur le plateau
        if move.was_jump and move.was_ejection:
            board.set_cell(row_s, col_s, jumper)
            board.set_cell(row_e, col_e, move.ejected_color)
            self._player_for_color(players, move.ejected_color).nb_pawn -= 1
            return True

        # cas 2b : annulation d'un saut — on remet les deux pions à leur place
        if move.was_jump:
            push_row, push_col = QometRules.push_destination(row_s, col_s, row_e, col_e)
            jumped: str = board.get_cell(push_row, push_col)
            board.set_cell(row_s, col_s, jumper)
            board.set_cell(row_e, col_e, jumped)
            board.clear_cell(push_row, push_col)
            return True

        # cas 3 : annulation d'un déplacement simple
        board.set_cell(row_s, col_s, jumper)
        board.clear_cell(row_e, col_e)
        return True