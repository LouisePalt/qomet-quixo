import pytest

from src.game.board import Board
from src.game.qomet_rules import QometRules

# tests Board Qomet — grille 7x7, 25 cases jouables
VALID_CELLS = QometRules.VALID_CELLS
EMPTY = "."


def make_board() -> Board:
    return Board(7, VALID_CELLS, empty=EMPTY)


def test_default_size_is_seven():
    """plateau Qomet = grille 7x7"""
    board = make_board()
    assert board.size == 7
    assert len(board.grid) == 7
    assert all(len(row) == 7 for row in board.grid)


def test_grid_starts_empty():
    """toutes les cases commencent a '.'"""
    board = make_board()
    for row in board.grid:
        for cell in row:
            assert cell == EMPTY


def test_valid_cells_count():
    """Qomet a exactement 25 cases jouables"""
    assert len(VALID_CELLS) == 25


def test_is_inside_on_valid_cell():
    """is_inside = dans les bornes 0..6 (meme hors losange)"""
    board = make_board()
    assert board.is_inside(3, 3)
    assert board.is_inside(0, 0)
    assert board.is_inside(6, 6)
    assert board.is_inside(0, 1)  # dans la grille mais pas jouable


def test_is_inside_on_invalid_cell():
    """hors grille : False"""
    board = make_board()
    assert not board.is_inside(-1, 0)
    assert not board.is_inside(7, 3)
    assert not board.is_inside(3, 7)


def test_is_valid_cell_on_playable_cell():
    """is_valid_cell = case dans VALID_CELLS (le losange)"""
    board = make_board()
    assert board.is_valid_cell(3, 3)
    assert board.is_valid_cell(0, 0)
    assert board.is_valid_cell(6, 6)


def test_is_valid_cell_on_non_playable_cell():
    """dans la grille mais hors losange -> pas jouable"""
    board = make_board()
    assert not board.is_valid_cell(0, 1)
    assert not board.is_valid_cell(5, 4)
    assert not board.is_valid_cell(4, 0)


def test_is_inside_outside_grid():
    """meme verif que test_is_inside_on_invalid_cell (coords negatives / trop grandes)"""
    board = make_board()
    assert not board.is_inside(-1, 0)
    assert not board.is_inside(7, 3)
    assert not board.is_inside(3, 7)


def test_get_cell_outside_grid_raises():
    """get_cell hors grille -> ValueError"""
    board = make_board()
    with pytest.raises(ValueError):
        board.get_cell(-1, 0)
    with pytest.raises(ValueError):
        board.get_cell(7, 3)


def test_set_cell_outside_grid_raises():
    """set_cell hors grille -> ValueError"""
    board = make_board()
    with pytest.raises(ValueError):
        board.set_cell(7, 3, "X")


def test_set_then_get_cell():
    """pose puis lecture sur une case valide"""
    board = make_board()
    board.set_cell(3, 3, "X")
    assert board.get_cell(3, 3) == "X"


def test_overwrite_cell():
    """on peut ecraser une case deja occupee"""
    board = make_board()
    board.set_cell(3, 3, "X")
    board.set_cell(3, 3, "O")
    assert board.get_cell(3, 3) == "O"


def test_is_empty_on_empty():
    """case vide -> is_empty True"""
    board = make_board()
    assert board.is_empty(3, 3)


def test_is_empty_on_occupied():
    """case occupee -> is_empty False"""
    board = make_board()
    board.set_cell(3, 3, "X")
    assert not board.is_empty(3, 3)


def test_clear_cell():
    """clear remet la case a vide"""
    board = make_board()
    board.set_cell(3, 3, "X")
    board.clear_cell(3, 3)
    assert board.is_empty(3, 3)


def test_reset_clears_all():
    """reset vide toutes les cases jouables"""
    board = make_board()
    for (r, c) in VALID_CELLS:
        board.set_cell(r, c, "X")
    board.reset()
    for (r, c) in VALID_CELLS:
        assert board.is_empty(r, c)


def test_copy_is_independent():
    """copy utilise par clone GameState / Minimax — modif copie != original"""
    board = make_board()
    board.set_cell(3, 3, "X")

    copy = board.copy()
    assert copy.get_cell(3, 3) == "X"

    copy.set_cell(3, 3, "O")
    assert board.get_cell(3, 3) == "X"
    assert copy.get_cell(3, 3) == "O"


def test_copy_has_same_size():
    """la copie garde la meme taille de grille"""
    board = make_board()
    copy = board.copy()
    assert copy.size == board.size
