from src.ai.mid_ai import MidAI
from src.game.board import Board
from src.game.game_state import GameState
from src.game.player import Player
from src.game.qomet_rules import QometRules


def test_mid_ai_returns_valid_move():
    """MidAI retourne un coup valide sur un plateau vide."""
    rules = QometRules()
    player_x = Player("X", "ai", 7)
    player_o = Player("O", "human", 7)
    game = GameState(player_x, player_o, Board(7, QometRules.VALID_CELLS))
    ai = MidAI(player_x)

    move = ai.choose_move(game, rules)

    assert move is not None
    assert rules.is_valid_move(game.board, move, player_x)


def test_mid_ai_plays_winning_move_immediately():
    """MidAI joue le coup gagnant quand il est disponible."""
    rules = QometRules()
    player_x = Player("X", "ai", 5)
    player_o = Player("O", "human", 7)
    game = GameState(player_x, player_o, Board(7, QometRules.VALID_CELLS))

    # 3 pions en place, il manque (3,3) pour gagner
    for (r, c) in [(2, 2), (2, 3), (3, 2)]:
        game.board.set_cell(r, c, "X")

    ai = MidAI(player_x)
    move = ai.choose_move(game, rules)

    clone = game.clone()
    clone_player = clone.players[clone.player_turn]
    rules.apply_move(clone.board, move, clone_player, clone.players)
    assert rules.get_winner(clone.board, "X") == "X"


def test_mid_ai_blocks_opponent_winning_move():
    """MidAI bloque l'adversaire quand il est à 1 coup de gagner."""
    rules = QometRules()
    player_x = Player("X", "ai", 7)
    player_o = Player("O", "human", 5)
    game = GameState(player_x, player_o, Board(7, QometRules.VALID_CELLS))

    # O a 3 pions, manque (3,3) pour gagner
    for (r, c) in [(2, 2), (2, 3), (3, 2)]:
        game.board.set_cell(r, c, "O")

    ai = MidAI(player_x)
    move = ai.choose_move(game, rules)

    clone = game.clone()
    clone_player = clone.players[clone.player_turn]
    rules.apply_move(clone.board, move, clone_player, clone.players)
    assert rules.get_winner(clone.board, "O") is None


def test_mid_ai_targets_strategic_center():
    """MidAI pose son premier pion sur (3,3) sur plateau vide."""
    rules = QometRules()
    player_x = Player("X", "ai", 7)
    player_o = Player("O", "human", 7)
    game = GameState(player_x, player_o, Board(7, QometRules.VALID_CELLS))

    ai = MidAI(player_x)
    move = ai.choose_move(game, rules)

    assert (move.row_end, move.col_end) == (3, 3)
