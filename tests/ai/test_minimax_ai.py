from src.ai.minimax_ai import MinimaxAI
from src.game.board import Board
from src.game.game_state import GameState
from src.game.player import Player
from src.game.qomet_rules import QometRules
from src.game.rules import Rules

# tests minimax de base (choose_move_advanced) - HardAI en herite
def _make_game() -> tuple[GameState, Rules]:
    p1 = Player("X", "ai", 7)
    p2 = Player("O", "human", 7)
    return GameState(p1, p2, Board(7, QometRules.VALID_CELLS)), QometRules()


def test_choose_move_advanced_finds_winning_move():
    """minimax voit la victoire en 1 coup, meme setup que test_hard_ai"""
    game, rules = _make_game()
    #3 pions X, il manque (3,3)
    for (r, c) in [(2, 2), (2, 3), (3, 2)]:
        game.board.set_cell(r, c, "X")
    game.players[0].nb_pawn = 5

    ai = MinimaxAI(depth=2)
    move = ai.choose_move_advanced(game, rules, order_mode="full")

    game_copy = game.clone()
    game_copy.apply_move(rules, move)
    assert rules.get_winner(game_copy.board, "X") == "X"


def test_choose_move_advanced_blocks_opponent_win():
    """bloque quand O menace le carré"""
    game, rules = _make_game()
    for (r, c) in [(2, 2), (2, 3), (3, 2)]:
        game.board.set_cell(r, c, "O")

    ai = MinimaxAI(depth=2)
    move = ai.choose_move_advanced(game, rules, order_mode="full")

    game_copy = game.clone()
    game_copy.apply_move(rules, move)
    assert rules.get_winner(game_copy.board, "O") is None


def test_push_pop_ordering_does_not_corrupt_state():
    """_order_moves_amelioree simule des coups mais remet l'etat apres"""
    game, rules = _make_game()
    player = game.players[game.player_turn]
    moves = rules.get_valid_moves(game.board, player)[:5]

    ai = MinimaxAI(depth=2)
    ordered = ai._order_moves_amelioree(game, moves, rules, player)
    assert game.status == "running"
    assert game.player_turn == 0
    assert len(ordered) == len(moves)
