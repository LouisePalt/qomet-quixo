from src.game.board import Board
from src.game.player import Player
from src.game.game_state import GameState
from src.game.qomet_rules import QometRules
from src.game.move import Move

# tests GameState Qomet : coups, clone, push/pop, KO, hash zobrist (7 pions / joueur)

def make_game(player1: Player, player2: Player) -> GameState:
    return GameState(player1, player2, Board(7, QometRules.VALID_CELLS))


def test_valid_moves_at_start():
    """plateau vide : au moins un coup legal pour X"""
    player1 = Player("X", "human", 7)
    player2 = Player("O", "human", 7)
    game = make_game(player1, player2)
    rules = QometRules()

    moves = rules.get_valid_moves(game.board, player1)
    assert len(moves) > 0


def test_apply_move():
    """pose en (3,3) : case remplie, reserve -1, tour passé a O"""
    player1 = Player("X", "human", 7)
    player2 = Player("O", "human", 7)
    game = make_game(player1, player2)
    rules = QometRules()

    move = Move(None, None, 3, 3)
    assert rules.is_valid_move(game.board, move, player1) == True

    game.apply_move(rules, move)
    # pose depuis la reserve : nb_pawn passe de 7 a 6
    assert game.board.get_cell(3, 3) == "X"
    assert player1.nb_pawn == 6
    assert game.player_turn == 1


def test_winning_move_preserves_board():
    """coup gagnant : plateau garde la config gagnante (pas de reset)"""
    player1 = Player("X", "human", 7)
    player2 = Player("O", "human", 7)
    game = make_game(player1, player2)
    rules = QometRules()

    for (r, c) in [(2, 2), (2, 3), (3, 2)]:
        game.board.set_cell(r, c, "X")
    # setup de fin : il manque juste (3,3) pour fermer le carre
    player1.nb_pawn = 5

    valid, winner = game.apply_move(rules, Move(None, None, 3, 3))

    assert valid is True
    assert winner == "X"
    assert game.status == "game_over"
    #le plateau doiit etre dans la configuration de gagnant pas en reset
    assert game.board.get_cell(2, 2) == "X"
    assert game.board.get_cell(3, 3) == "X"


def test_no_move_accepted_after_game_over():
    """partie finie -> plus aucun coup accepte"""
    player1 = Player("X", "human", 7)
    player2 = Player("O", "human", 7)
    game = make_game(player1, player2)
    rules = QometRules()

    for (r, c) in [(2, 2), (2, 3), (3, 2)]:
        game.board.set_cell(r, c, "X")
    player1.nb_pawn = 5
    valid, winner = game.apply_move(rules, Move(None, None, 3, 3))
    assert valid is True and winner == "X" and game.status == "game_over"

    # coup après game_over : refusé, rien ne bouge
    turn_before = game.player_turn
    valid_after, _ = game.apply_move(rules, Move(None, None, 1, 1))
    assert valid_after is False
    assert game.board.is_empty(1, 1)
    assert game.player_turn == turn_before
    assert game.status == "game_over"


def test_clone_is_independent():
    """clone modifie ou joue sans toucher l'original"""
    player1 = Player("X", "human", 7)
    player2 = Player("O", "human", 7)
    game = make_game(player1, player2)
    rules = QometRules()

    cloned = game.clone()

    # le clone sert aux simulations (Minimax) : il doit etre independant
    cloned.players[0].nb_pawn = 0
    assert game.players[0].nb_pawn == 7

    cloned2 = game.clone()
    cloned2.apply_move(rules, Move(None, None, 3, 3))
    assert game.board.get_cell(3, 3) == "."
    assert game.players[0].nb_pawn == 7
    assert game.player_turn == 0


def test_initial_state():
    """partie neuve : running, tour 0, pas de gagnant"""
    player1 = Player("X", "human", 7)
    player2 = Player("O", "human", 7)
    game = make_game(player1, player2)
    assert game.status == "running"
    assert game.player_turn == 0
    assert game.winner is None


def test_switch_turn():
    """switch_turn alterne 0 <-> 1"""
    player1 = Player("X", "human", 7)
    player2 = Player("O", "human", 7)
    game = make_game(player1, player2)
    game.switch_turn()
    assert game.player_turn == 1
    game.switch_turn()
    assert game.player_turn == 0


def test_invalid_move_keeps_turn_and_pawns():
    """coup illegal : tour et reserve inchanges"""
    player1 = Player("X", "human", 7)
    player2 = Player("O", "human", 7)
    game = make_game(player1, player2)
    rules = QometRules()

    valid, winner = game.apply_move(rules, Move(None, None, 0, 1))
    assert valid is False
    assert winner is None
    assert game.player_turn == 0
    assert player1.nb_pawn == 7


def test_reset_returns_to_initial_state():
    """reset remet plateau + joueurs comme au depart"""
    player1 = Player("X", "human", 7)
    player2 = Player("O", "human", 7)
    game = make_game(player1, player2)
    rules = QometRules()

    game.apply_move(rules, Move(None, None, 3, 3))
    new_p1 = Player("X", "human", 7)
    new_p2 = Player("O", "human", 7)
    game.reset(new_p1, new_p2)

    assert game.status == "running"
    assert game.player_turn == 0
    assert game.winner is None
    assert game.board.is_empty(3, 3)
    assert game.players[0].nb_pawn == 7


def test_push_pop_restores_state():
    """push puis pop = annulation propre du coup"""
    player1 = Player("X", "human", 7)
    player2 = Player("O", "human", 7)
    game = make_game(player1, player2)
    rules = QometRules()

    move = Move(None, None, 3, 3)
    snapshot = game.push_move(rules, move)

    assert snapshot is not None
    assert game.board.get_cell(3, 3) == "X"
    assert player1.nb_pawn == 6
    assert game.player_turn == 1

    game.pop_move(rules, move, snapshot)

    assert game.board.get_cell(3, 3) == "."
    assert player1.nb_pawn == 7
    assert game.player_turn == 0
    assert game.status == "running"
    assert game.winner is None


def test_push_pop_after_winning_move():
    """pop apres coup gagnant remet la partie en cours"""
    player1 = Player("X", "human", 5)
    player2 = Player("O", "human", 7)
    game = make_game(player1, player2)
    rules = QometRules()
    #on pose 3 pions X pour faire une ligne gagnante
    for (r, c) in [(2, 2), (2, 3), (3, 2)]:
        game.board.set_cell(r, c, "X")

    move = Move(None, None, 3, 3) #on pose le pion gagnant en (3,3)
    snapshot = game.push_move(rules, move)

    assert snapshot is not None
    assert game.winner == "X"
    assert game.status == "game_over"

    game.pop_move(rules, move, snapshot)

    assert game.winner is None
    assert game.status == "running"
    assert game.player_turn == 0
    assert game.board.get_cell(3, 3) == "."
    assert player1.nb_pawn == 5


def test_push_invalid_move_returns_none():
    """push sur coup illegal : None, état intact"""
    player1 = Player("X", "human", 7)
    player2 = Player("O", "human", 7)
    game = make_game(player1, player2)
    rules = QometRules()

    snapshot = game.push_move(rules, Move(None, None, 0, 1))

    # push_move fait "tout ou rien" : si le coup est illegal, retourne None
    assert snapshot is None
    assert game.player_turn == 0
    assert player1.nb_pawn == 7


def test_ko_forbids_immediate_board_reversal_after_push():
    """apres poussee : interdit de remettre le plateau dans l'etat d'avant (KO)"""
    player_x = Player("X", "human", 7)
    player_o = Player("O", "human", 7)
    game = make_game(player_x, player_o)
    rules = QometRules()

    game.board.set_cell(3, 2, "X")
    game.board.set_cell(3, 3, "O")
    #recup la signature du plateau avant coup : elle servira de "KO interdit"
    forbidden = game.board.position_signature()
    # on force le tour sur X pour faire la poussee tout de suite
    game.player_turn = 0

    # poussee (3,2)->(3,3) : ça arme le KO pour la position "retour arrière"
    assert game.apply_move(rules, Move(3, 2, 3, 3))[0] is True
    assert game.ko_forbidden_signature == forbidden
    assert game.board.get_cell(3, 3) == "X"
    assert game.board.get_cell(3, 4) == "O"
    assert game.player_turn == 1

    # le coup inverse immediat rendrait le plateau dans l'etat KO : refus
    assert not game.is_valid_move(rules, Move(3, 4, 3, 3))
    # apply_move doit egalement etre refuse (et ne rien modifier)
    assert game.apply_move(rules, Move(3, 4, 3, 3))[0] is False


def test_ko_cleared_after_other_move_allows_same_position_later():
    """KO leve apres d'autres coups -> repoussee inverse redevient legale"""
    player_x = Player("X", "human", 7)
    player_o = Player("O", "human", 7)
    game = make_game(player_x, player_o)
    rules = QometRules()

    game.board.set_cell(3, 2, "X")
    game.board.set_cell(3, 3, "O")
    game.player_turn = 0

    game.apply_move(rules, Move(3, 2, 3, 3))
    assert game.apply_move(rules, Move(3, 4, 3, 5))[0] is True
    assert game.ko_forbidden_signature is None
    # une fois la signature KO effacé, le retour dans l'etat precedent redevient legal

    game.apply_move(rules, Move(3, 3, 3, 2))
    game.apply_move(rules, Move(3, 5, 3, 4))
    game.apply_move(rules, Move(3, 2, 3, 1))
    assert game.is_valid_move(rules, Move(3, 4, 3, 3))
    assert game.apply_move(rules, Move(3, 4, 3, 3))[0] is True


def test_ko_not_set_after_non_push_move():
    """deplacement simple sans poussee -> pas de KO"""
    player_x = Player("X", "human", 7)
    player_o = Player("O", "human", 7)
    game = make_game(player_x, player_o)
    rules = QometRules()

    game.board.set_cell(3, 3, "X")
    game.apply_move(rules, Move(3, 3, 3, 4))
    assert game.ko_forbidden_signature is None


def test_zobrist_hash_stable_after_push_pop():
    """hash zobrist identique avant/apres push+pop (pour la TT HardAI)"""
    from src.ai.transposition import board_zobrist_hash

    player1 = Player("X", "human", 7)
    player2 = Player("O", "human", 7)
    game = make_game(player1, player2)
    rules = QometRules()
    game.init_search_hash()

    move = Move(None, None, 3, 3)
    snapshot = game.push_move(rules, move)
    game.pop_move(rules, move, snapshot)

    expected = board_zobrist_hash(
        game.board, game.player_turn, player1.nb_pawn, player2.nb_pawn
    )
    assert game.zobrist_hash == expected


def test_placement_after_ejection_decrements_reserve_once():
    """regression : simul KO ne doit pas toucher la vraie reserve (sinon -2 pions)"""
    player_x = Player("X", "human", 7)
    player_o = Player("O", "human", 5)
    game = make_game(player_x, player_o)
    rules = QometRules()

    # X pousse O hors plateau en (3,0)
    game.board.set_cell(3, 1, "X")
    game.board.set_cell(3, 0, "O")
    game.player_turn = 0

    valid, _ = game.apply_move(rules, Move(3, 1, 3, 0))
    # la premiere poussee arme le KO, mais ne doit pas "manger" la reserve en double
    assert valid is True
    assert player_o.nb_pawn == 6  # O recupere le pion ejecte
    assert game.ko_forbidden_signature is not None
    assert game.player_turn == 1

    # pose O juste apres : reserve baisse d'1 seul (6 -> 5)
    valid, _ = game.apply_move(rules, Move(None, None, 5, 5))
    assert valid is True
    assert player_o.nb_pawn == 5
    assert game.board.get_cell(5, 5) == "O"
