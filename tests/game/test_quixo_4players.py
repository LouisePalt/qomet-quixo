"""Tests de la règle Quixo à 4 joueurs : le 'point' d'orientation des cubes.

En équipes de 2, un cube marqué ne peut être repris que par le coéquipier vers
qui son point est orienté. La victoire reste fondée sur la couleur (peu importe
le point). Les cubes neutres restent libres pour tous.
"""

from src.ai.evaluator import QuixoEvaluator
from src.ai.hard_ai import HardAI
from src.ai.mid_ai import MidAI
from src.game.board import Board
from src.game.game_state import GameState
from src.game.move import Move
from src.game.player import Player
from src.game.quixo_rules import QuixoRules


def _quixo_board() -> Board:
    """board Quixo 5x5 initialisé en neutre (N)"""
    return Board(5, QuixoRules.VALID_CELLS, initial_value=QuixoRules.NEUTRAL)


def _state_4p() -> GameState:
    """etat Quixo a 4 joueurs (2 equipes X/O)"""
    # 2 équipes de 2 : sièges 0 et 2 = équipe X, sièges 1 et 3 = équipe O
    return GameState(
        Player("X", "human", 0), Player("O", "human", 0), _quixo_board(),
        Player("X", "human", 0), Player("O", "human", 0),
    )


def _snapshot(state: GameState):
    """capture (cells + dots) pour verifier un vrai restore après undo"""
    cells = [[state.board.get_cell(r, c) for c in range(5)] for r in range(5)]
    dots = [[state.board.get_dot(r, c) for c in range(5)] for r in range(5)]
    return cells, dots


def test_seats_are_assigned():
    """GameState attribue bien les sieges 0 à 3 dans l'ordre"""
    state = _state_4p()
    assert [p.seat for p in state.players] == [0, 1, 2, 3]


def test_neutral_cube_is_free_for_everyone():
    """un cube neutre peut etre pris par n'importe quel joueur"""
    state = _state_4p()
    rules = QuixoRules()
    assert rules.is_valid_move(state.board, Move(0, 0, 0, 4), state.players[0])
    assert rules.is_valid_move(state.board, Move(0, 0, 0, 4), state.players[2])


def test_dot_restricts_to_the_pointed_teammate():
    """une fois marqué, seul le siege pointé peut reprendre le cube"""
    state = _state_4p()
    rules = QuixoRules()
    move = Move(0, 0, 0, 4)
    move.dot_seat = 0 # A1 (siège 0) marque, point vers lui-même
    state.apply_move(rules, move)

    take = Move(0, 4, 0, 0)
    assert rules.is_valid_move(state.board, take, state.players[0]) is True # A1 peut reprendre son cube
    assert rules.is_valid_move(state.board, take, state.players[2]) is False  # A2 ne peut pas


def test_dot_can_be_handed_to_teammate():
    """le joueur actif peut orienter le point vers son coequipier"""
    state = _state_4p()
    rules = QuixoRules()
    move = Move(0, 0, 0, 4)
    move.dot_seat = 2 # A1 oriente le point vers son coéquipier A2
    state.apply_move(rules, move)

    take = Move(0, 4, 0, 0)
    assert rules.is_valid_move(state.board, take, state.players[2]) is True # A2 peut reprendre son cube
    assert rules.is_valid_move(state.board, take, state.players[0]) is False  # A1 ne peut plus


def test_cannot_take_opponent_cube_regardless_of_dot():
    """un joueur adverse ne reprend jamais un cube de l'autre equipe"""
    state = _state_4p()
    rules = QuixoRules()
    move = Move(0, 0, 0, 4)
    move.dot_seat = 0
    state.apply_move(rules, move) # cube X en (0,4)
    assert rules.is_valid_move(state.board, Move(0, 4, 0, 0), state.players[1]) is False


def test_apply_undo_restores_cells_and_dots():
    """undo doit restaurer a la fois les symbols et les dots"""
    state = _state_4p()
    rules = QuixoRules()
    before = _snapshot(state)
    move = Move(0, 0, 0, 4)
    move.dot_seat = 2
    rules.apply_move(state.board, move, state.players[0], state.players)
    rules.undo_move(state.board, move, state.players[0], state.players)
    assert _snapshot(state) == before


def test_get_valid_moves_offers_self_and_teammate_dots():
    """en 4 joueurs, chaque coup est propose en 2 variantes : point vers soi (siege 2) ou vers le coequipier (siege 0)"""
    state = _state_4p()
    rules = QuixoRules()
    moves = rules.get_valid_moves(state.board, state.players[2])  #A2 (siege 2, coequipier siege 0)
    assert moves
    # aucune orientation parasite : uniquement soi ou le coequipier de la meme equipe
    assert all(m.dot_seat in (2, 0) for m in moves)
    # les deux orientations sont bien proposees
    assert any(m.dot_seat == 2 for m in moves)
    assert any(m.dot_seat == 0 for m in moves)
    # pour un meme coup (memes coordonnees) on a exactement les deux variantes
    coords = [(m.row_start, m.col_start, m.row_end, m.col_end) for m in moves]
    for coord in set(coords):
        seats = {m.dot_seat for m in moves
                 if (m.row_start, m.col_start, m.row_end, m.col_end) == coord}
        assert seats == {0, 2}


def test_get_valid_moves_two_players_only_orients_to_self():
    """en 2 joueurs (pas de coequipier), le point pointe toujours vers le joueur lui-meme"""
    state = GameState(Player("X", "human", 0), Player("O", "human", 0), _quixo_board())
    rules = QuixoRules()
    moves = rules.get_valid_moves(state.board, state.players[0])  # siege 0, aucun coequipier
    assert moves
    assert all(m.dot_seat == 0 for m in moves)


def test_mid_ai_acts_for_its_own_seat_not_teammate():
    """Régression : en 4 joueurs, MidAI pour le siège 2 doit jouer un coup LÉGAL
    pour le siège 2 — pas pour son coéquipier siège 0 (bug du match par couleur)."""
    state = _state_4p()
    rules = QuixoRules()
    # A1 (siège 0) marque un cube vers lui-même : A2 (siège 2) ne peut pas le reprendre
    m = Move(0, 0, 0, 4)
    m.dot_seat = 0
    state.apply_move(rules, m)
    state.player_turn = 2  # au tour de A2 (siège 2, couleur X)

    move = MidAI(state.players[2], evaluator=QuixoEvaluator()).choose_move(state, rules)
    assert move is not None
    assert rules.is_valid_move(state.board, move, state.players[2])
    # le point est orienté vers un siège de SON équipe (soi-même ou son coéquipier),
    # jamais vers un adversaire
    assert move.dot_seat in (2, 0)


def test_win_is_color_based_ignoring_dots():
    """la victoire Quixo 4j reste basee sur la couleur, pas sur les dots"""
    state = _state_4p()
    rules = QuixoRules()
    for c in range(5):
        state.board.set_cell(0, c, "X")
        state.board.set_dot(0, c, 0 if c % 2 == 0 else 2) #points melangés A1/A2
    assert rules.get_winner(state.board, "X") == "X"


def _hard_quixo_ai() -> HardAI:
    """HardAI Quixo non chronometré (recherche complete a profondeur fixe) comme en prod"""
    return HardAI(
        depth=2, max_time_sec=None, evaluator=QuixoEvaluator(),
        use_tt=False, order_mode="full",
    )


def test_hard_ai_returns_legal_team_oriented_move_4p():
    """en 4 joueurs, HardAI renvoie un coup LEGAL dont le point vise SON equipe (soi ou coequipier)"""
    state = _state_4p()  # X,O,X,O : equipe X = sieges 0 et 2
    rules = QuixoRules()
    move = _hard_quixo_ai().choose_move(state, rules)
    assert move is not None
    assert rules.is_valid_move(state.board, move, state.players[0])
    assert move.dot_seat in (0, 2)  # jamais vers un adversaire (sieges 1 ou 3)


def test_hard_ai_hands_dot_to_teammate_when_it_improves_position():
    """L'IA choisit TACTIQUEMENT d'orienter le point vers son coequipier quand cela mene a une meilleure position evaluée

    Une victoire ne depend jamais du point (on ne reprend jamais son propre cube
    pour completer une ligne). En revanche l'orientation change les coups LEGAUX
    futurs : ici la position est saturee de sorte que la seule continuation qui
    ameliore la couleur X est que le COEQUIPIER reprenne le cube pose et le
    repositionne. HardAI doit donc confier le point au coequipier.

    Sieges consecutifs (0 et 1 = equipe X, 2 et 3 = equipe O) pour isoler le
    mecanisme : le coequipier (siege 1) joue juste apres le siege 0, donc la
    recherche a profondeur 2 suffit a voir le gain.
    """
    grid = [
        ["X", "X", "N", "O", "X"],
        ["X", "#", "#", "#", "O"],
        ["X", "#", "#", "#", "X"],
        ["O", "#", "#", "#", "O"],
        ["O", "X", "X", "O", "X"],
    ]
    dots = {(0, 1): 0, (2, 4): 0, (0, 4): 1, (1, 0): 0,
            (4, 1): 0, (4, 4): 1, (0, 0): 0, (2, 0): 0, (4, 2): 0}

    board = _quixo_board()
    for r in range(5):
        for c in range(5):
            if (r, c) in QuixoRules.VALID_CELLS:
                board.set_cell(r, c, grid[r][c])
    for (r, c), seat in dots.items():
        board.set_dot(r, c, seat)

    state = GameState(
        Player("X", "ai_hard", 0), Player("X", "human", 0), board,
        Player("O", "human", 0), Player("O", "human", 0),
    )
    rules = QuixoRules()
    assert state.players[0].teammate_seat == 1  # le coequipier du siege 0 est le siege 1

    move = _hard_quixo_ai().choose_move(state, rules)
    assert move is not None
    assert rules.is_valid_move(state.board, move, state.players[0])
    # le coup le mieux evalue confie le point au coequipier (siege 1), pas a soi
    assert move.dot_seat == 1
