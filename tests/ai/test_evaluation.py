from src.ai.evaluation import (
    WIN_SCORE,
    adjust_win_score,
    evaluate_mid_style,
    _count_potentiel_squares,
    _is_critical_danger,
)
from src.game.board import Board
from src.game.game_state import GameState
from src.game.player import Player
from src.game.qomet_rules import QometRules

# tests eval Qomet (evaluate_mid_style, carrés potentiels, danger) - Mid + Hard s'en servent
def _make_state() -> GameState:
    p1 = Player("X", "human", 7)
    p2 = Player("O", "human", 7)
    board = Board(7, QometRules.VALID_CELLS)
    return GameState(p1, p2, board)


def test_empty_board_is_neutral():
    """plateau vide : eval a 0 des deux cotes"""
    state = _make_state()
    assert evaluate_mid_style(state, "X") == 0
    assert evaluate_mid_style(state, "O") == 0


def test_winning_position_returns_win_score():
    """carré gagnant : WIN_SCORE (ou -WIN_SCORE pour l'adv)"""
    state = _make_state()
    for (r, c) in [(2, 2), (2, 3), (3, 2), (3, 3)]:
        state.board.set_cell(r, c, "X")

    assert evaluate_mid_style(state, "X") == WIN_SCORE
    assert evaluate_mid_style(state, "O") == -WIN_SCORE


def test_almost_square_is_detected():
    """3 pions en L comptent plus : bonus presque-carré"""
    state = _make_state()
    for (r, c) in [(2, 2), (2, 3), (3, 2)]:
        state.board.set_cell(r, c, "X")

    assert _count_potentiel_squares(state.board, "X") >= 8  # 3 + bonus presque-carré


def test_blocked_square_does_not_count():
    """case manquante bloquee par O : score baisse"""
    state = _make_state()
    for (r, c) in [(2, 2), (2, 3), (3, 2)]:
        state.board.set_cell(r, c, "X")

    score_open = _count_potentiel_squares(state.board, "X")
    state.board.set_cell(3, 3, "O")
    score_blocked = _count_potentiel_squares(state.board, "X")

    # carré (2,2)-(3,3) plus complet pcq O sur (3,3)
    assert score_blocked < score_open


def test_adjust_win_score_prefers_faster_win():
    """minimax prefere une win en un nombre minimum de plies (score un peu plus haut)"""
    assert adjust_win_score(WIN_SCORE, 0) == WIN_SCORE
    assert adjust_win_score(WIN_SCORE, 3) == WIN_SCORE - 3
    assert adjust_win_score(-WIN_SCORE, 2) == -WIN_SCORE + 2


def test_adjust_win_score_on_winning_eval():
    """adjust_win_score sur une vraie position déjà gagnante"""
    state = _make_state()
    for (r, c) in [(2, 2), (2, 3), (3, 2), (3, 3)]:
        state.board.set_cell(r, c, "X")

    raw = evaluate_mid_style(state, "X")
    assert adjust_win_score(raw, ply_from_root=2) == WIN_SCORE - 2


def test_evaluate_mid_style_sign_matches_position():
    """X devant : score positif pour X, negatif pour O"""
    state = _make_state()
    for (r, c) in [(2, 2), (2, 3), (3, 2)]:
        state.board.set_cell(r, c, "X")

    assert evaluate_mid_style(state, "X") > 0
    assert evaluate_mid_style(state, "O") < 0


def test_critical_danger_detects_opponent_almost_square():
    """adv a 3/4 du carré : danger critique"""
    state = _make_state()
    for (r, c) in [(2, 2), (2, 3), (3, 2)]:
        state.board.set_cell(r, c, "O")

    assert _is_critical_danger(state.board, "O") is True
