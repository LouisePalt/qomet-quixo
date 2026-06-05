from src.game.player import Player

# tests Player : attributs de base + reserve + seat par defaut

def test_create_player():
    """creation d'un joueur humain avec 7 pions"""
    player = Player("X", "human", 7)
    assert player.player_color == "X"
    assert player.player_type == "human"
    assert player.nb_pawn == 7


def test_create_ai_player():
    """player_type peut etre une IA"""
    player = Player("O", "ai_hard", 7)
    assert player.player_type == "ai_hard"


def test_decrement_nb_pawn():
    """la reserve se decremente normalement"""
    player = Player("X", "human", 7)
    player.nb_pawn -= 1
    assert player.nb_pawn == 6


def test_zero_pawns_allowed():
    """0 pion est un etat valide"""
    player = Player("X", "human", 0)
    assert player.nb_pawn == 0


def test_seat_is_none_before_game_state_assigns_it():
    """verif de precondition sur player : seat(position dans la liste des joueurs) vaut None tant que GameState ne l'a pas attribué"""
    player = Player("X", "human", 7)
    assert player.seat is None
