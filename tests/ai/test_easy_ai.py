from src.ai.easy_ai import EasyAI
from src.game.board import Board
from src.game.player import Player
from src.game.game_state import GameState
from src.game.qomet_rules import QometRules

# tests EasyAI - coup aleatoire legal, tournois : test_tournoi_ia.py
def test_player_turn():
    """EasyAI joue et le tour passe bien a l'autre joueur"""
    player1 = Player("X", "ai_easy", 7)
    player2 = Player("O", "human", 7)

    game = GameState(player1, player2, Board(7, QometRules.VALID_CELLS))
    rules = QometRules()
    ai = EasyAI()

    move = ai.choose_move(game, rules)

    assert move is not None
    game.apply_move(rules, move)
    assert game.player_turn == 1


def test_valid_move_ia():
    """le coup renvoye est dans la liste des coups legaux"""
    player1 = Player("X", "ai_easy", 7)
    player2 = Player("O", "human", 7)

    game = GameState(player1, player2, Board(7, QometRules.VALID_CELLS))
    rules = QometRules()
    ai = EasyAI()

    move = ai.choose_move(game, rules)

    assert move is not None
    assert move in rules.get_valid_moves(game.board, player1)
