from src.game.board import Board
from src.game.move import Move
from src.game.player import Player
from src.game.qomet_rules import QometRules

# Qomet se joue sur une grille 7x7 dont seules certaines cases sont jouables.
VALID_CELLS = QometRules.VALID_CELLS


def qomet_board() -> Board:
    """fabrique un board Qomet vide 7x7 avec les cases jouables officielles"""
    return Board(7, VALID_CELLS, empty=".")


# tests de is_valid_move : depots
def _players(x_reserve: int = 7, o_reserve: int = 7) -> list[Player]:
    """2 joueurs X/O avec reserve configurable (utile pour les cas limites)"""
    return [Player("X", "human", x_reserve), Player("O", "human", o_reserve)]

# tests de is_valid_move : placements

def test_placement_on_empty_valid_cell():
    """placement sur case jouable vide"""
    board = qomet_board()
    rules = QometRules()
    player = Player("X", "human", 7)
    assert rules.is_valid_move(board, Move(None, None, 3, 3), player)


def test_placement_with_no_pawn_invalid():
    """placement interdit sans pions"""
    board = qomet_board()
    rules = QometRules()
    player = Player("X", "human", 0)
    assert not rules.is_valid_move(board, Move(None, None, 3, 3), player)


def test_placement_on_occupied_cell_invalid():
    """placement interdit sur cellule occupee"""
    board = qomet_board()
    board.set_cell(3, 3, "X")
    rules = QometRules()
    player = Player("X", "human", 7)
    assert not rules.is_valid_move(board, Move(None, None, 3, 3), player)


def test_placement_outside_valid_cells_invalid():
    """placement hors cases jouables interdit"""
    board = qomet_board()
    rules = QometRules()
    player = Player("X", "human", 7)
    # (0,1) n'est pas une case jouable de Qomet
    assert not rules.is_valid_move(board, Move(None, None, 0, 1), player)


# tests de is_valid_move : deplacements simples

def test_orthogonal_displacement_valid():
    """deplacement orthogonal legal (rails)"""
    board = qomet_board()
    board.set_cell(3, 3, "X")
    rules = QometRules()
    player = Player("X", "human", 7)
    assert rules.is_valid_move(board, Move(3, 3, 3, 4), player)


def test_diagonal_displacement_valid():
    """deplacement diagonal legal (rails)"""
    board = qomet_board()
    board.set_cell(3, 3, "X")
    rules = QometRules()
    player = Player("X", "human", 7)
    assert rules.is_valid_move(board, Move(3, 3, 4, 4), player)


def test_diagonal_displacement_along_main_diagonals():
    """les pas diagonaux d'une case sont autorises si la case cible est reliée par les rails"""
    board = qomet_board()
    board.set_cell(3, 3, "X")
    rules = QometRules()
    player = Player("X", "human", 7)
    assert rules.is_valid_move(board, Move(3, 3, 2, 2), player)
    assert rules.is_valid_move(board, Move(3, 3, 2, 4), player)
    assert rules.is_valid_move(board, Move(3, 3, 4, 4), player)


def test_diagonal_displacement_without_rail_rejected():
    """diagonale sans rail direct interdite"""
    board = qomet_board()
    board.set_cell(3, 3, "X")
    rules = QometRules()
    player = Player("X", "human", 7)
    # pas de rail direct (saut de case sur la diagonale ou hors graphe)
    assert not rules.is_valid_move(board, Move(3, 3, 1, 1), player)
    assert not rules.is_valid_move(board, Move(1, 3, 2, 2), player)


def test_two_cell_displacement_invalid():
    """deplacement de 2 cases interdit"""
    board = qomet_board()
    board.set_cell(3, 3, "X")
    rules = QometRules()
    player = Player("X", "human", 7)
    assert not rules.is_valid_move(board, Move(3, 3, 3, 5), player)


def test_zero_displacement_invalid():
    """start == end interdit"""
    board = qomet_board()
    board.set_cell(3, 3, "X")
    rules = QometRules()
    player = Player("X", "human", 7)
    assert not rules.is_valid_move(board, Move(3, 3, 3, 3), player)


def test_displacement_from_opponent_piece_invalid():
    """interdit de deplacer une piece adverse"""
    board = qomet_board()
    board.set_cell(3, 3, "O")
    rules = QometRules()
    player = Player("X", "human", 7)
    assert not rules.is_valid_move(board, Move(3, 3, 3, 4), player)


def test_displacement_from_empty_invalid():
    """interdit de deplacer depuis une case vide"""
    board = qomet_board()
    rules = QometRules()
    player = Player("X", "human", 7)
    assert not rules.is_valid_move(board, Move(3, 3, 3, 4), player)


def test_displacement_to_invalid_cell():
    """deplacement vers case non jouable interdit"""
    board = qomet_board()
    board.set_cell(0, 0, "X")
    rules = QometRules()
    player = Player("X", "human", 7)
    # depuis (0,0), seul le pas diagonal vers (1,1) tombe sur une case jouable
    assert not rules.is_valid_move(board, Move(0, 0, 0, 1), player)
    assert not rules.is_valid_move(board, Move(0, 0, 1, 0), player)
    assert rules.is_valid_move(board, Move(0, 0, 1, 1), player)


# tests de is_valid_move : sauts

def test_jump_orthogonal_valid():
    """saut orthogonal legal avec poussée"""
    board = qomet_board()
    board.set_cell(3, 3, "X")
    board.set_cell(3, 4, "O")
    rules = QometRules()
    player = Player("X", "human", 7)
    # X(3,3) saute O(3,4) et le pousse en (3,5)
    assert rules.is_valid_move(board, Move(3, 3, 3, 4), player)


def test_jump_blocked_when_landing_occupied():
    """saut invalide si la case de poussée est occupée"""
    board = qomet_board()
    board.set_cell(3, 3, "X")
    board.set_cell(3, 4, "O")
    board.set_cell(3, 5, "X")  # case de poussée occupée
    rules = QometRules()
    player = Player("X", "human", 7)
    assert not rules.is_valid_move(board, Move(3, 3, 3, 4), player)


def test_ejection_off_board_is_valid():
    """expulsion hors plateau valide"""
    board = qomet_board()
    board.set_cell(3, 1, "X")
    board.set_cell(3, 0, "O")
    rules = QometRules()
    player = Player("X", "human", 7)
    # la poussee mene en (3,-1), hors plateau : O est éjecté, le coup est valide
    assert rules.is_valid_move(board, Move(3, 1, 3, 0), player)


def test_voluntary_exit_from_border_cell():
    """sortie volontaire depuis une bordure valide"""
    board = qomet_board()
    board.set_cell(3, 0, "X")
    rules = QometRules()
    player = Player("X", "human", 7)
    assert rules.is_valid_move(board, Move(3, 0, 3, 0), player)


def test_voluntary_exit_invalid_from_interior():
    """sortie volontaire depuis interieur interdite"""
    board = qomet_board()
    board.set_cell(3, 3, "X")
    rules = QometRules()
    player = Player("X", "human", 7)
    assert not rules.is_valid_move(board, Move(3, 3, 3, 3), player)


def test_apply_voluntary_exit_returns_pawn_to_reserve():
    """sortie volontaire rend 1 pion en reserve"""
    board = qomet_board()
    board.set_cell(6, 3, "X")
    rules = QometRules()
    players = _players(x_reserve=6)
    player = players[0]
    rules.apply_move(board, Move(6, 3, 6, 3), player, players)
    assert board.is_empty(6, 3)
    assert player.nb_pawn == 7


def test_undo_voluntary_exit_restores_board():
    """undo sortie volontaire restaure plateau et reserve"""
    board = qomet_board()
    board.set_cell(0, 6, "X")
    rules = QometRules()
    players = _players(x_reserve=6)
    player = players[0]
    move = Move(0, 6, 0, 6)
    rules.apply_move(board, move, player, players)
    rules.undo_move(board, move, player, players)
    assert board.get_cell(0, 6) == "X"
    assert player.nb_pawn == 6


def test_jump_on_column_6_pushes_to_next_valid_cell():
    """(0,6)→(3,6) avec O sur (3,6) repousse O vers (6,6), pas vers une case fantôme."""
    board = qomet_board()
    board.set_cell(0, 6, "X")
    board.set_cell(3, 6, "O")
    rules = QometRules()
    players = _players()
    player = players[0]
    move = Move(0, 6, 3, 6)
    assert rules.is_valid_move(board, move, player)
    assert rules.push_destination(0, 6, 3, 6) == (6, 6)
    rules.apply_move(board, move, player, players)
    assert board.get_cell(3, 6) == "X"
    assert board.get_cell(6, 6) == "O"
    assert move.was_jump and not move.was_ejection


def test_cannot_push_own_star():
    """On ne pousse jamais sa propre étoile : se déplacer sur une de ses étoiles est interdit."""
    board = qomet_board()
    board.set_cell(3, 1, "X")
    board.set_cell(3, 2, "X")  # case d'arrivée occupée par une étoile à soi
    rules = QometRules()
    players = _players()
    player = players[0]
    assert not rules.is_valid_move(board, Move(3, 1, 3, 2), player)


def test_can_push_opponent_star():
    """En revanche, pousser une étoile adverse vers une case vide reliée reste valide."""
    board = qomet_board()
    board.set_cell(3, 1, "X")
    board.set_cell(3, 2, "O")
    rules = QometRules()
    players = _players()
    assert rules.is_valid_move(board, Move(3, 1, 3, 2), players[0])


def test_jump_interior_no_push_cell_is_invalid():
    """Éjection autorisée uniquement depuis une case de bordure : pousser depuis
    une case intérieure sans case de continuation (ici (4,4)) est interdit."""
    board = qomet_board()
    board.set_cell(3, 4, "X")
    board.set_cell(4, 4, "O")
    rules = QometRules()
    players = _players()
    player = players[0]
    move = Move(3, 4, 4, 4)
    assert not rules.is_valid_move(board, move, player)


# tests de apply_move

def test_apply_placement_decrements_pawns():
    """apply_move d'un depot consomme 1 pion de reserve"""
    board = qomet_board()
    rules = QometRules()
    players = _players()
    player = players[0]
    rules.apply_move(board, Move(None, None, 3, 3), player, players)
    assert board.get_cell(3, 3) == "X"
    assert player.nb_pawn == 6


def test_apply_displacement():
    """apply_move deplacement simple"""
    board = qomet_board()
    board.set_cell(3, 3, "X")
    rules = QometRules()
    players = _players()
    player = players[0]
    rules.apply_move(board, Move(3, 3, 3, 4), player, players)
    assert board.is_empty(3, 3)
    assert board.get_cell(3, 4) == "X"


def test_apply_jump_pushes_second_pawn():
    """apply_move saut avec poussee d'une 2e piece"""
    board = qomet_board()
    board.set_cell(3, 3, "X")
    board.set_cell(3, 4, "O")
    rules = QometRules()
    players = _players()
    player = players[0]
    rules.apply_move(board, Move(3, 3, 3, 4), player, players)
    assert board.is_empty(3, 3)
    assert board.get_cell(3, 4) == "X"
    assert board.get_cell(3, 5) == "O"


def test_apply_ejection_returns_opponent_to_reserve():
    """une ejection renvoie 1 pion dans la reserve adverse"""
    board = qomet_board()
    board.set_cell(3, 1, "X")
    board.set_cell(3, 0, "O")
    rules = QometRules()
    players = _players()
    player = players[0]
    opponent = players[1]
    rules.apply_move(board, Move(3, 1, 3, 0), player, players)
    assert board.get_cell(3, 0) == "X"
    assert board.is_empty(3, 1)
    assert opponent.nb_pawn == 8


def test_apply_invalid_move_returns_false():
    """apply_move invalide : renvoie False"""
    board = qomet_board()
    rules = QometRules()
    players = _players()
    player = players[0]
    assert rules.apply_move(board, Move(None, None, 0, 1), player, players) is False


def test_apply_invalid_move_does_not_modify_state():
    """apply_move invalide ne touche pas l'etat"""
    board = qomet_board()
    rules = QometRules()
    players = _players()
    player = players[0]
    rules.apply_move(board, Move(None, None, 0, 1), player, players)
    assert player.nb_pawn == 7
    for (r, c) in VALID_CELLS:
        assert board.is_empty(r, c)


# tests de get_winner

def test_no_winner_on_empty_board():
    """pas de gagnant sur plateau vide"""
    board = qomet_board()
    rules = QometRules()
    assert rules.get_winner(board, "X") is None


def test_winner_2x2_square():
    """carré 2x2 complet : X gagne"""
    board = qomet_board()
    for (r, c) in [(2, 2), (2, 3), (3, 2), (3, 3)]:
        board.set_cell(r, c, "X")
    rules = QometRules()
    assert rules.get_winner(board, "X") == "X"


def test_winner_3x3_square():
    """carré 3x3 complet : O gagne"""
    board = qomet_board()
    for (r, c) in [(1, 1), (1, 3), (3, 1), (3, 3)]:
        board.set_cell(r, c, "O")
    rules = QometRules()
    assert rules.get_winner(board, "O") == "O"


def test_winner_largest_square():
    """carrés aux coins : X gagne"""
    board = qomet_board()
    for (r, c) in [(0, 0), (0, 6), (6, 0), (6, 6)]:
        board.set_cell(r, c, "X")
    rules = QometRules()
    assert rules.get_winner(board, "X") == "X"


def test_mixed_corners_is_not_a_winning_square():
    """coins mélangés : aucun gagnant"""
    board = qomet_board()
    for (r, c) in [(2, 2), (2, 3), (3, 2)]:
        board.set_cell(r, c, "X")
    board.set_cell(3, 3, "O")
    rules = QometRules()
    assert rules.get_winner(board, "X") is None
    assert rules.get_winner(board, "O") is None


def test_lonely_pieces_no_winner():
    """pieces isolées : pas de gagnant"""
    board = qomet_board()
    board.set_cell(3, 3, "X")
    board.set_cell(2, 2, "O")
    rules = QometRules()
    assert rules.get_winner(board, "X") is None


def test_opponent_winning_takes_priority():
    """si deux carres, l'adversaire prend la win"""
    board = qomet_board()
    for (r, c) in [(2, 2), (2, 3), (3, 2), (3, 3)]:
        board.set_cell(r, c, "X")
    for (r, c) in [(0, 0), (0, 6), (6, 0), (6, 6)]:
        board.set_cell(r, c, "O")
    rules = QometRules()
    # le dernier joueur est X, mais O a aussi un carre -> O gagne
    assert rules.get_winner(board, "X") == "O"


# tests de get_valid_moves

def test_get_valid_moves_at_start_includes_placements():
    """au debut, toutes les cases jouables doivent apparaitre en depots"""
    board = qomet_board()
    rules = QometRules()
    player = Player("X", "human", 7)
    moves = rules.get_valid_moves(board, player)
    placements = [m for m in moves if m.row_start is None]
    assert len(placements) == len(VALID_CELLS)


def test_get_valid_moves_no_placements_when_no_pawn():
    board = qomet_board()
    board.set_cell(3, 3, "X")
    rules = QometRules()
    player = Player("X", "human", 0)
    moves = rules.get_valid_moves(board, player)
    assert [m for m in moves if m.row_start is None] == []


def test_get_valid_moves_includes_displacements():
    """sans reserve, on garde les deplacements depuis ses pions dejà posés"""
    board = qomet_board()
    board.set_cell(3, 3, "X")
    rules = QometRules()
    player = Player("X", "human", 0)
    moves = rules.get_valid_moves(board, player)
    targets = {(m.row_end, m.col_end) for m in moves}
    expected = {(3, 2), (3, 4), (2, 3), (4, 3), (4, 4)}
    assert expected.issubset(targets)


def test_get_valid_moves_only_own_pieces():
    """si la case contient O, X ne peut pas jouer"""
    board = qomet_board()
    board.set_cell(3, 3, "O")
    rules = QometRules()
    player = Player("X", "human", 0)
    moves = rules.get_valid_moves(board, player)
    assert moves == []


# tests de undo_move

def test_undo_placement_restores_state():
    """undo placement restaure la case et la reserve"""
    board = qomet_board()
    rules = QometRules()
    players = _players()
    player = players[0]
    move = Move(None, None, 3, 3)
    rules.apply_move(board, move, player, players)
    rules.undo_move(board, move, player, players)
    assert board.is_empty(3, 3)
    assert player.nb_pawn == 7


def test_undo_displacement_restores_state():
    """undo deplacement restaure position + reserve"""
    board = qomet_board()
    board.set_cell(3, 3, "X")
    rules = QometRules()
    players = _players()
    player = players[0]
    move = Move(3, 3, 3, 4)
    rules.apply_move(board, move, player, players)
    rules.undo_move(board, move, player, players)
    assert board.get_cell(3, 3) == "X"
    assert board.is_empty(3, 4)
    assert player.nb_pawn == 7


def test_undo_jump_restores_state():
    """undo d'un saut doit remettre les 2 pions comme avant"""
    board = qomet_board()
    board.set_cell(3, 3, "X")
    board.set_cell(3, 4, "O")
    rules = QometRules()
    players = _players()
    player = players[0]
    move = Move(3, 3, 3, 4)
    rules.apply_move(board, move, player, players)
    rules.undo_move(board, move, player, players)
    assert board.get_cell(3, 3) == "X"
    assert board.get_cell(3, 4) == "O"
    assert board.is_empty(3, 5)
