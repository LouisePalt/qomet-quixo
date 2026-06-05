from fastapi.testclient import TestClient

from app import app
from src.ai.evaluator import QuixoEvaluator
from src.ai.hard_ai import HardAI
from src.ai.mid_ai import MidAI
from src.game.board import Board
from src.game.game_state import GameState
from src.game.player import Player
from src.game.quixo_rules import QuixoRules

# tests IA Quixo (2j + 4j) + smoke API — tournois -> test_tournoi_ia.py


def _quixo_board() -> Board:
    return Board(5, QuixoRules.VALID_CELLS, initial_value=QuixoRules.NEUTRAL)


def _state_2p(board: Board) -> GameState:
    return GameState(Player("X", "ai_mid", 0), Player("O", "human", 0), board)


def _state_4p(board: Board) -> GameState:
    return GameState(
        Player("X", "ai_mid", 0), Player("O", "human", 0), board,
        Player("A", "human", 0), Player("B", "human", 0),
    )


def _mid_ai(state: GameState) -> MidAI:
    return MidAI(state.players[0], evaluator=QuixoEvaluator())


def _hard_ai(depth: int = 2) -> HardAI:
    return HardAI(
        depth=depth,
        max_time_sec=None,
        evaluator=QuixoEvaluator(),
        use_tt=False,
        order_mode="full",
    )


def _winning_row_board() -> Board:
    board = _quixo_board()
    for col in range(1, 5):
        board.set_cell(0, col, "X")
    return board


def _suicide_setup_board() -> Board:
    """glisser (0,0) -> (0,4) complete X mais offre aussi une win O"""
    board = _quixo_board()
    board.set_cell(0, 0, QuixoRules.NEUTRAL)
    for col in range(1, 5):
        board.set_cell(0, col, "X")
    for col in range(5):
        board.set_cell(4, col, "O")
    return board


def test_mid_ai_returns_valid_quixo_move_2p():
    """Mid renvoie un coup legal en Quixo 2j"""
    rules = QuixoRules()
    state = _state_2p(_quixo_board())
    move = _mid_ai(state).choose_move(state, rules)
    assert move is not None
    assert rules.is_valid_move(state.board, move, state.players[0])


def test_hard_ai_returns_valid_quixo_move_2p():
    """Hard renvoie un coup legal en Quixo 2j"""
    rules = QuixoRules()
    state = _state_2p(_quixo_board())
    move = _hard_ai().choose_move(state, rules)
    assert move is not None
    assert rules.is_valid_move(state.board, move, state.players[0])


def test_mid_ai_returns_valid_quixo_move_4p():
    """Mid en 4j : joueur identifié par siege, pas par couleur"""
    rules = QuixoRules()
    state = _state_4p(_quixo_board())
    move = _mid_ai(state).choose_move(state, rules)
    assert move is not None
    assert rules.is_valid_move(state.board, move, state.players[0])


def test_hard_ai_returns_valid_quixo_move_4p():
    """Hard en 4j, coup legal pour le bon joueur"""
    rules = QuixoRules()
    state = _state_4p(_quixo_board())
    move = _hard_ai().choose_move(state, rules)
    assert move is not None
    assert rules.is_valid_move(state.board, move, state.players[0])


def test_mid_ai_plays_immediate_winning_move():
    """Mid prend la win quand une ligne est complétable en 1 coup"""
    rules = QuixoRules()
    state = _state_2p(_winning_row_board())
    move = _mid_ai(state).choose_move(state, rules)
    clone = state.clone()
    clone.apply_move(rules, move)
    assert rules.get_winner(clone.board, "X") == "X"


def test_hard_ai_plays_immediate_winning_move():
    """Hard prend la win immediate aussi"""
    rules = QuixoRules()
    state = _state_2p(_winning_row_board())
    move = _hard_ai().choose_move(state, rules)
    clone = state.clone()
    clone.apply_move(rules, move)
    assert rules.get_winner(clone.board, "X") == "X"


def test_mid_ai_avoids_suicide_move():
    """Mid evite le coup qui gagne mais laisse l'adv gagner derriere"""
    rules = QuixoRules()
    board = _suicide_setup_board()
    state = _state_2p(board)
    suicide = rules.get_valid_moves(board, state.players[0])
    suicide = [m for m in suicide if m.row_start == 0 and m.col_start == 0 and m.row_end == 0 and m.col_end == 4]
    assert suicide, "position de test : le coup suicide doit etre legal"

    move = _mid_ai(state).choose_move(state, rules)
    clone = state.clone()
    clone.apply_move(rules, move)
    assert rules.get_winner(clone.board, "X") != "O"


def test_hard_ai_avoids_suicide_move():
    """Hard evite le suicide aussi"""
    rules = QuixoRules()
    board = _suicide_setup_board()
    state = _state_2p(board)
    move = _hard_ai(depth=2).choose_move(state, rules)
    clone = state.clone()
    clone.apply_move(rules, move)
    assert rules.get_winner(clone.board, "X") != "O"


def test_quixo_api_start_and_mid_ai_responds():
    """smoke API : start quixo + coup humain : Mid répond"""
    client = TestClient(app)
    start = client.post(
        "/start",
        json={"player1_type": "human", "player2_type": "ai_mid", "game": "quixo"},
    )
    assert start.status_code == 200
    assert start.json()["status"] == "running"
    assert len(start.json()["board"]) == 5

    response = client.post(
        "/move",
        json={"row_start": 2, "col_start": 0, "row_end": 2, "col_end": 4},
    )
    body = response.json()
    assert body["valid"] is True
    assert body["player_turn"] == 0
    assert body["status"] in ("running", "game_over")


def test_quixo_api_start_and_hard_ai_responds():
    """smoke API : idem avec Hard"""
    client = TestClient(app)
    client.post(
        "/start",
        json={"player1_type": "human", "player2_type": "ai_hard", "game": "quixo"},
    )
    response = client.post(
        "/move",
        json={"row_start": 2, "col_start": 0, "row_end": 2, "col_end": 4},
    )
    body = response.json()
    assert body["valid"] is True
    assert body["player_turn"] == 0
    assert body["status"] in ("running", "game_over")
