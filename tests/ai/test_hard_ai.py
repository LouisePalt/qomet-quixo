from src.ai.hard_ai import HardAI
from src.game.board import Board
from src.game.game_state import GameState
from src.game.player import Player
from src.game.qomet_rules import QometRules

# tests unitaires HardAI (Qomet) - tournois IA vs IA : test_tournoi_ia.py

def test_hard_ai_returns_valid_move():
    """HardAI renvoie un coup legal sur plateau vide"""
    player1 = Player("X", "ai_hard", 7)
    player2 = Player("O", "human", 7)
    game = GameState(player1, player2, Board(7, QometRules.VALID_CELLS))
    rules = QometRules()
    ai = HardAI(depth=2)  # prof faible suffit, on teste juste la forme du coup

    move = ai.choose_move(game, rules)

    assert move is not None
    assert move in rules.get_valid_moves(game.board, player1)


def test_hard_ai_plays_immediate_winning_move():
    """HardAI prend la win quand c'est a 1 coup"""
    player1 = Player("X", "ai_hard", 5)
    player2 = Player("O", "human", 7)
    game = GameState(player1, player2, Board(7, QometRules.VALID_CELLS))
    rules = QometRules()
    #3 pions X, il manque (3,3) pour le carré, meme setup que test_mid_ai
    for (r, c) in [(2, 2), (2, 3), (3, 2)]:
        game.board.set_cell(r, c, "X")

    ai = HardAI(depth=1)  #profondeur 1 ok, la win est immediate dans l'arbre
    move = ai.choose_move(game, rules)

    game_copy = game.clone()
    game_copy.apply_move(rules, move)
    assert rules.get_winner(game_copy.board, "X") == "X"


def test_hard_ai_blocks_opponent_winning_move():
    """HardAI bloque quand l'adv est a 1 coup de gagner"""
    player1 = Player("X", "ai_hard", 7)
    player2 = Player("O", "human", 5)
    game = GameState(player1, player2, Board(7, QometRules.VALID_CELLS))
    rules = QometRules()
    #O menace (3,3), Hard doit bloquer avant de penser eval / tactique
    for (r, c) in [(2, 2), (2, 3), (3, 2)]:
        game.board.set_cell(r, c, "O")

    ai = HardAI(depth=2)
    move = ai.choose_move(game, rules)

    game_copy = game.clone()
    game_copy.apply_move(rules, move)
    assert rules.get_winner(game_copy.board, "O") is None
