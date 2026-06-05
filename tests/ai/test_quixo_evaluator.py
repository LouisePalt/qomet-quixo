from src.ai.evaluator import QuixoEvaluator
from src.game.board import Board
from src.game.game_state import GameState
from src.game.player import Player
from src.game.quixo_rules import QuixoRules

# tests eval Quixo — QuixoEvaluator, utilise par Mid/Hard en mode quixo
WIN = QuixoEvaluator.WIN_SCORE

def _board() -> Board:
    return Board(5, QuixoRules.VALID_CELLS, initial_value=QuixoRules.NEUTRAL)


def _state_2p(board: Board) -> GameState:
    return GameState(Player("X", "human"), Player("O", "human"), board)


def _state_4p(board: Board) -> GameState:
    return GameState(
        Player("X", "human"), Player("O", "human"), board,
        Player("A", "human"), Player("B", "human"),
    )


def test_neutral_board_scores_zero():
    """plateau neutre : score = 0"""
    state = _state_2p(_board())
    assert QuixoEvaluator().evaluate(state, "X") == 0


def test_my_full_line_is_a_win():
    """ligne complete X : score = WIN_SCORE"""
    board = _board()
    for col in range(5):
        board.set_cell(0, col, "X")  # 1ere ligne (bord), complete
    state = _state_2p(board)
    assert QuixoEvaluator().evaluate(state, "X") == WIN


def test_opponent_full_line_is_a_loss():
    """ligne O complete : score -win pour X et O gagne"""
    board = _board()
    for col in range(5):
        board.set_cell(0, col, "O")
    state = _state_2p(board)
    assert QuixoEvaluator().evaluate(state, "X") == -WIN


def test_more_pieces_in_a_line_is_better():
    """4 alignées + position neutre : score inversé pour O"""
    board = _board()
    for col in range(4):
        board.set_cell(0, col, "X")  # 4 pieces alignées X
    state = _state_2p(board)
    assert QuixoEvaluator().evaluate(state, "X") > 0
    assert QuixoEvaluator().evaluate(state, "O") < 0


def test_almost_complete_line_beats_scattered_pieces():
    """ligne quasi complete bat 4 coins eparpilles"""
    four = _board()
    for col in range(4):
        four.set_cell(0, col, "X")
    scattered = _board()
    scattered.set_cell(0, 0, "X")
    scattered.set_cell(4, 0, "X")
    scattered.set_cell(0, 4, "X")
    scattered.set_cell(4, 4, "X")  # 4 pièces dispersées
    e = QuixoEvaluator()
    assert e.evaluate(_state_2p(four), "X") > e.evaluate(_state_2p(scattered), "X")


def test_paranoid_subtracts_strongest_opponent_in_4p():
    """mode 4j : X evalue en soustrayant la pire menace adv (ici A)"""
    board = _board()
    for col in range(4):
        board.set_cell(0, col, "A")  # l'adversaire A est menaçant
    state = _state_4p(board)
    # du point de vue de X, la menace de A doit rendre la position négative
    assert QuixoEvaluator().evaluate(state, "X") < 0
