from typing import Optional

class Move:

    def __init__(self, row_start: int, col_start: int, row_end: int, col_end: int):
        if row_end < 0 or col_end < 0:
            raise ValueError("Position must be non-negative")

        elif isinstance(row_start, int) and isinstance(col_start, int):
            if row_start < 0 or col_start < 0:
                raise ValueError("Position must be non-negative")

        elif isinstance(row_start, int) or isinstance(col_start, int):
            raise ValueError("Start position can't be None and integer")

        self.row_start = row_start
        self.col_start = col_start
        self.row_end = row_end
        self.col_end = col_end
        self.was_jump: bool = False
        self.was_ejection: bool = False
        self.was_voluntary_exit: bool = False
        self.ejected_color: Optional[str] = None
        # Quixo 4 joueurs : orientation du point après ce coup (siège visé) et
        # sauvegarde du point d'origine du cube pris (pour annuler le coup).
        self.dot_seat: Optional[int] = None
        self.dot_origin: Optional[int] = None

    def __eq__(self, other):
        if not isinstance(other, Move):
            return False
        return self.row_start == other.row_start and self.col_start == other.col_start and self.row_end == other.row_end and self.col_end == other.col_end