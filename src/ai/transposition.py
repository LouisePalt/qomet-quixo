import random
from typing import Dict, Tuple

from src.game.qomet_rules import QometRules

# hash zobrist : on associe une valeur aléatoire à chaque case / couleur / tour / réserve
# le hash d'une position = xor de toutes ces valeurs (permet de reconnaitre une position déjà vue)
_EMPTY = 0
_X = 1
_O = 2

_zobrist_cell: Dict[Tuple[int, int, int], int] = {}
_zobrist_turn: Dict[int, int] = {}
_zobrist_reserve: Dict[Tuple[int, int], int] = {}


def _init_zobrist():
    # remplit les tables une seule fois au démarrage
    if _zobrist_cell:
        return
    random.seed(1)  # toujours les mêmes clés à chaque partie
    for cell in QometRules.VALID_CELLS:
        for piece in (_EMPTY, _X, _O):
            _zobrist_cell[(cell[0], cell[1], piece)] = random.randint(1, 2**31)
    for turn in (0, 1):
        _zobrist_turn[turn] = random.randint(1, 2**31)
    for player_idx in (0, 1):
        for reserve in range(-2, 25):  # marge pour push/pop (nb_pawn ne doit pas rester < 0 en prod)
            _zobrist_reserve[(player_idx, reserve)] = random.randint(1, 2**31)


def _piece_code(cell):
    if cell == "X":
        return _X
    if cell == "O":
        return _O
    return _EMPTY


def board_zobrist_hash(board, player_turn, p1_reserve, p2_reserve):
    """calcule le hash complet d'une position (plateau + tour + réserves)"""
    _init_zobrist()
    h = 0
    for (r, c) in QometRules.VALID_CELLS:
        h ^= _zobrist_cell[(r, c, _piece_code(board.get_cell(r, c)))]
    h ^= _zobrist_turn[player_turn]
    h ^= _zobrist_reserve[(0, p1_reserve)]
    h ^= _zobrist_reserve[(1, p2_reserve)]
    return h


def zobrist_flip_cell(h, row, col, old_cell, new_cell):
    """met à jour le hash quand une case change (xor ancien puis nouveau)"""
    _init_zobrist()
    old_c = _piece_code(old_cell)
    new_c = _piece_code(new_cell)
    if old_c != new_c:
        h ^= _zobrist_cell[(row, col, old_c)]
        h ^= _zobrist_cell[(row, col, new_c)]
    return h


def zobrist_flip_turn(h, old_turn, new_turn):
    _init_zobrist()
    if old_turn != new_turn:
        h ^= _zobrist_turn[old_turn]
        h ^= _zobrist_turn[new_turn]
    return h


def zobrist_flip_reserve(h, player_idx, old_nb, new_nb):
    _init_zobrist()
    if old_nb != new_nb:
        h ^= _zobrist_reserve[(player_idx, old_nb)]
        h ^= _zobrist_reserve[(player_idx, new_nb)]
    return h


class TranspositionTable:
    """mémorise les scores déjà calculés pour éviter de refaire le même travail"""

    EXACT = 0   # score exact
    LOWER = 1   # borne inf (coupe beta)
    UPPER = 2   # borne sup (coupe alpha)

    def __init__(self, max_entries=500000):
        self._store = {}  # clé zobrist -> (score, profondeur, flag)
        self._max_entries = max_entries

    def clear(self):
        self._store.clear()

    def lookup(self, key, depth, alpha, beta):
        entry = self._store.get(key)
        if entry is None:
            return None
        score, stored_depth, flag = entry
        if stored_depth < depth:
            return None
        if flag == self.EXACT:
            return score
        if flag == self.LOWER and score >= beta:
            return score
        if flag == self.UPPER and score <= alpha:
            return score
        return None

    def store(self, key, depth, score, flag):
        # table pleine : on vide tout (simple mais ça marche)
        if len(self._store) >= self._max_entries:
            self._store.clear()
        existing = self._store.get(key)
        if existing is None or existing[1] <= depth:
            self._store[key] = (score, depth, flag)
