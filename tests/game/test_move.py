import pytest

from src.game.move import Move

# tests Move : validation des coordonnées + égalité d'objets

def test_placement_move():
    """un depot a row/col start = None et une destination valide"""
    move = Move(None, None, 3, 3)
    assert move.row_start is None
    assert move.col_start is None
    assert move.row_end == 3
    assert move.col_end == 3


def test_displacement_move():
    """un deplacement garde bien start et end"""
    move = Move(2, 3, 3, 3)
    assert move.row_start == 2
    assert move.col_start == 3
    assert move.row_end == 3
    assert move.col_end == 3


def test_negative_row_end_raises():
    """row_end negative : ValueError"""
    with pytest.raises(ValueError):
        Move(None, None, -1, 3)


def test_negative_col_end_raises():
    """col_end negative : ValueError"""
    with pytest.raises(ValueError):
        Move(None, None, 3, -1)


def test_negative_row_start_raises():
    """row_start negative : ValueError"""
    with pytest.raises(ValueError):
        Move(-1, 3, 3, 3)


def test_negative_col_start_raises():
    """col_start negative : ValueError"""
    with pytest.raises(ValueError):
        Move(2, -1, 3, 3)


def test_partial_none_start_raises():
    """start partiel (None/int) interdit (placement de début partiel)"""
    with pytest.raises(ValueError):
        Move(None, 3, 3, 3)
    with pytest.raises(ValueError):
        Move(2, None, 3, 3)


def test_equal_moves():
    """2 moves memes coordonnées sont egaux"""
    a = Move(None, None, 3, 3)
    b = Move(None, None, 3, 3)
    assert a == b


def test_different_moves_not_equal():
    """1 coord. differente : pas egaux"""
    a = Move(None, None, 3, 3)
    b = Move(None, None, 3, 4)
    assert a != b


def test_move_not_equal_to_other_type():
    """comparaison d'un move a un autre type : False"""
    a = Move(None, None, 3, 3)
    assert a != "Move(None, None, 3, 3)"
    assert a != (None, None, 3, 3)
