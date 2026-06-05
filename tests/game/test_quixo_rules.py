from src.game.board import Board
from src.game.move import Move
from src.game.player import Player
from src.game.quixo_rules import QuixoRules

# tests QuixoRules 2 joueurs : glissades ligne/colonne, win, undo
# plateau 5x5, cubes neutres "N" au depart (les tests Quixo 4j sont dans test_quixo_4players.py)

ALL_CELLS = {(r, c) for r in range(5) for c in range(5)}

def quixo_board() -> Board:
    """board Quixo 5x5 vide, toutes les cases jouables, valeur initiale N"""
    return Board(5, ALL_CELLS, empty=".", initial_value="N")


# tests de is_valid_move

def test_horizontal_slide_from_neutral_valid():
    """glissade horizontale depuis un cube neutre : coup valide"""
    board = quixo_board()
    rules = QuixoRules()
    player = Player("X", "human")
    assert rules.is_valid_move(board, Move(2, 0, 2, 4), player)


def test_vertical_slide_from_neutral_valid():
    """glissade verticale depuis un cube neutre : coup valide"""
    board = quixo_board()
    rules = QuixoRules()
    player = Player("X", "human")
    assert rules.is_valid_move(board, Move(0, 2, 4, 2), player)


def test_slide_from_own_color_valid():
    """on peut glisser un cube deja a sa couleur : coup valide"""
    board = quixo_board()
    board.set_cell(0, 0, "X")
    rules = QuixoRules()
    player = Player("X", "human")
    assert rules.is_valid_move(board, Move(0, 0, 0, 4), player)


def test_slide_from_opponent_color_invalid():
    """coup interdit : partir d'un cube adverse"""
    board = quixo_board()
    board.set_cell(0, 0, "O")
    rules = QuixoRules()
    player = Player("X", "human")
    assert not rules.is_valid_move(board, Move(0, 0, 0, 4), player)


def test_diagonal_move_invalid():
    """coup interdit : ni meme ligne ni meme colonne"""
    board = quixo_board()
    rules = QuixoRules()
    player = Player("X", "human")
    assert not rules.is_valid_move(board, Move(0, 0, 4, 4), player)


def test_zero_move_invalid():
    """coup interdit : start == end"""
    board = quixo_board()
    rules = QuixoRules()
    player = Player("X", "human")
    assert not rules.is_valid_move(board, Move(2, 2, 2, 2), player)


def test_move_outside_board_invalid():
    """coordonnees hors grille : coup interdit"""
    board = quixo_board()
    rules = QuixoRules()
    player = Player("X", "human")
    assert not rules.is_valid_move(board, Move(0, 0, 0, 5), player)


# tests de apply_move

def test_apply_horizontal_slide():
    """glissade horizontale : le cube va au bout, les autres decallent"""
    board = quixo_board()
    rules = QuixoRules()
    player = Player("X", "human")
    rules.apply_move(board, Move(2, 0, 2, 4), player)
    assert board.get_cell(2, 4) == "X"
    assert [board.get_cell(2, c) for c in range(5)] == ["N", "N", "N", "N", "X"]


def test_apply_vertical_slide():
    """glissade verticale vers le bas"""
    board = quixo_board()
    rules = QuixoRules()
    player = Player("X", "human")
    rules.apply_move(board, Move(0, 2, 4, 2), player)
    assert board.get_cell(4, 2) == "X"
    assert [board.get_cell(r, 2) for r in range(5)] == ["N", "N", "N", "N", "X"]


def test_apply_slide_backwards():
    """glissade dans l'autre sens (droite vers gauche)"""
    board = quixo_board()
    rules = QuixoRules()
    player = Player("O", "human")
    rules.apply_move(board, Move(0, 4, 0, 0), player)
    assert board.get_cell(0, 0) == "O"
    assert [board.get_cell(0, c) for c in range(5)] == ["O", "N", "N", "N", "N"]


def test_neutral_cube_becomes_player_color():
    """un cube N(neutre) pris devient la couleur du joueur a l'arrivee"""
    board = quixo_board()
    rules = QuixoRules()
    player = Player("X", "human")
    rules.apply_move(board, Move(1, 0, 1, 4), player)
    assert board.get_cell(1, 4) == "X"


def test_apply_invalid_move_returns_false():
    """apply_move illegal : renvoie False et plateau reste inchangé"""
    board = quixo_board()
    rules = QuixoRules()
    player = Player("X", "human")
    assert rules.apply_move(board, Move(0, 0, 4, 4), player) is False


# tests de get_winner

def test_no_winner_on_neutral_board():
    """plateau tout neutre : pas de gagnant"""
    board = quixo_board()
    rules = QuixoRules()
    assert rules.get_winner(board, "X") is None


def test_winner_full_row():
    """ligne complete de X : victoire X"""
    board = quixo_board()
    for c in range(5):
        board.set_cell(0, c, "X")
    rules = QuixoRules()
    assert rules.get_winner(board, "X") == "X"


def test_winner_full_column():
    """colonne complete de O : victoire O"""
    board = quixo_board()
    for r in range(5):
        board.set_cell(r, 2, "O")
    rules = QuixoRules()
    assert rules.get_winner(board, "O") == "O"


def test_winner_main_diagonal():
    """diagonale principale completée de O : victoire de O"""
    board = quixo_board()
    for d in range(5):
        board.set_cell(d, d, "O")
    rules = QuixoRules()
    assert rules.get_winner(board, "O") == "O"


def test_winner_anti_diagonal():
    """anti-diagonale complete"""
    board = quixo_board()
    for d in range(5):
        board.set_cell(d, 4 - d, "X")
    rules = QuixoRules()
    assert rules.get_winner(board, "X") == "X"


def test_both_lines_opponent_wins():
    """si les 2 equipes ont une ligne, l'adversaire gagne (regle Quixo)"""
    board = quixo_board()
    for c in range(5):
        board.set_cell(0, c, "X")
    for c in range(5):
        board.set_cell(4, c, "O")
    rules = QuixoRules()
    assert rules.get_winner(board, "X") == "O"


# tests de get_valid_moves

def test_valid_moves_are_all_legal():
    """get_valid_moves ne renvoie que des coups is_valid_move"""
    board = quixo_board()
    rules = QuixoRules()
    player = Player("X", "human")
    moves = rules.get_valid_moves(board, player)
    assert len(moves) > 0
    assert all(rules.is_valid_move(board, m, player) for m in moves)


def test_valid_moves_skip_opponent_cells():
    """aucun coup ne part d'une case adverse"""
    board = quixo_board()
    board.set_cell(0, 0, "O")
    rules = QuixoRules()
    player = Player("X", "human")
    moves = rules.get_valid_moves(board, player)
    assert all((m.row_start, m.col_start) != (0, 0) for m in moves)


def test_valid_moves_only_neutral_or_own_starts():
    """departs possibles = N ou sa propre couleur"""
    board = quixo_board()
    board.set_cell(0, 0, "O")
    board.set_cell(1, 0, "X")
    rules = QuixoRules()
    player = Player("X", "human")
    moves = rules.get_valid_moves(board, player)
    starts = {(m.row_start, m.col_start) for m in moves}
    for (r, c) in starts:
        assert board.get_cell(r, c) in ("N", "X")


# tests de undo_move

def test_undo_horizontal_slide_restores_board():
    """undo remet la grille comme avant (glissade horizontale)"""
    board = quixo_board()
    board.set_cell(2, 0, "X")
    rules = QuixoRules()
    player = Player("X", "human")
    snapshot = [row[:] for row in board.grid]
    move = Move(2, 0, 2, 4)
    rules.apply_move(board, move, player)
    rules.undo_move(board, move, player)
    assert board.grid == snapshot


def test_undo_horizontal_slide_backwards_restores_board():
    """undo marche aussi en sens inverse"""
    board = quixo_board()
    board.set_cell(2, 4, "X")
    rules = QuixoRules()
    player = Player("X", "human")
    snapshot = [row[:] for row in board.grid]
    move = Move(2, 4, 2, 0)
    rules.apply_move(board, move, player)
    rules.undo_move(board, move, player)
    assert board.grid == snapshot


def test_undo_vertical_slide_restores_board():
    """undo sur glissade verticale"""
    board = quixo_board()
    board.set_cell(0, 3, "O")
    rules = QuixoRules()
    player = Player("O", "human")
    snapshot = [row[:] for row in board.grid]
    move = Move(0, 3, 4, 3)
    rules.apply_move(board, move, player)
    rules.undo_move(board, move, player)
    assert board.grid == snapshot


def test_undo_invalid_move_returns_false():
    """undo d'un coup jamais joué : false"""
    board = quixo_board()
    rules = QuixoRules()
    player = Player("X", "human")
    assert rules.undo_move(board, Move(0, 0, 4, 4), player) is False
