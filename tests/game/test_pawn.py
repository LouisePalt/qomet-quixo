from src.game.pawn import Pawn

# tests Pawn : objet data simple (id + couleur)

def test_create_pawn():
    """creation de base avec id/couleur"""
    pawn = Pawn(1, "X")
    assert pawn.pawn_id == 1
    assert pawn.pawn_color == "X"


def test_create_pawn_other_color():
    """autre couleur/id pour verifier pas de logique cachee"""
    pawn = Pawn(42, "O")
    assert pawn.pawn_id == 42
    assert pawn.pawn_color == "O"
