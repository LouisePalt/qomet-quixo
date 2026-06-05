from src.ai.easy_ai import EasyAI
from src.ai.evaluator import QuixoEvaluator
from src.ai.hard_ai import HardAI
from src.ai.mid_ai import MidAI
from src.game.board import Board
from src.game.game_state import GameState
from src.game.player import Player
from src.game.qomet_rules import QometRules
from src.game.quixo_rules import QuixoRules

SEEDS = [1, 7, 42]
MAX_PLIES = 60
QUIXO_PLIES = 100
QOMET_HARD_MID_PLIES = 200


def _play_qomet_game(ai_x, ai_o, max_plies: int = MAX_PLIES) -> str | None:
    """Joue une partie Qomet entre deux IA, retourne le gagnant ou None."""
    rules = QometRules()
    player_x = Player("X", "ai", 7)
    player_o = Player("O", "ai", 7)
    game = GameState(player_x, player_o, Board(7, QometRules.VALID_CELLS))

    for _ in range(max_plies):
        if game.status == "game_over":
            break
        current_color = game.players[game.player_turn].player_color
        ai = ai_x if current_color == "X" else ai_o
        move = ai.choose_move(game, rules)
        if move is None:
            break
        game.apply_move(rules, move)

    return game.winner


def _play_quixo_game(ai_x, ai_o, max_plies: int = QUIXO_PLIES) -> str | None:
    """Joue une partie Quixo entre deux IA, retourne le gagnant ou None."""
    rules = QuixoRules()
    player_x = Player("X", "ai", 0)
    player_o = Player("O", "ai", 0)
    game = GameState(
        player_x,
        player_o,
        Board(5, QuixoRules.VALID_CELLS, initial_value=QuixoRules.NEUTRAL),
    )

    for _ in range(max_plies):
        if game.status == "game_over":
            break
        current = game.players[game.player_turn]
        ai = ai_x if current.player_color == "X" else ai_o
        move = ai.choose_move(game, rules)
        if move is None:
            break
        game.apply_move(rules, move)

    return game.winner


def _qomet_hard(depth: int = 2, max_time_sec: float | None = None) -> HardAI:
    return HardAI(depth=depth, max_time_sec=max_time_sec)


def _quixo_mid(color: str) -> MidAI:
    return MidAI(Player(color, "ai", 0), evaluator=QuixoEvaluator())


def _quixo_hard(depth: int = 2) -> HardAI:
    return HardAI(
        depth=depth,
        max_time_sec=None,
        evaluator=QuixoEvaluator(),
        use_tt=False,
        order_mode="full",
    )


# Qomet : Mid vs Easy

def test_mid_beats_easy_majority_qomet():
    """MidAI gagne au moins 2 parties sur 3 contre EasyAI."""
    mid_wins = 0
    for seed in SEEDS:
        winner = _play_qomet_game(MidAI(Player("X", "ai", 7)), EasyAI(seed=seed))
        if winner == "X":
            mid_wins += 1
    print(f"MidAI a gagné {mid_wins}/3 contre EasyAI (Qomet)")
    assert mid_wins >= 2, f"MidAI a gagné {mid_wins}/3 contre EasyAI (Qomet)"


def test_easy_does_not_beat_mid_majority_qomet():
    """EasyAI ne gagne pas la majorité contre MidAI (même en jouant X)."""
    easy_wins = 0
    for seed in SEEDS:
        winner = _play_qomet_game(EasyAI(seed=seed), MidAI(Player("O", "ai", 7)))
        if winner == "X":
            easy_wins += 1
    print(f"EasyAI a gagné {easy_wins}/3 contre MidAI (Qomet)")
    assert easy_wins <= 1, f"EasyAI a gagné {easy_wins}/3 contre MidAI (Qomet)"


# Qomet : Hard vs Easy

def test_hard_beats_easy_majority_qomet():
    """HardAI gagne au moins 2 parties sur 3 contre EasyAI."""
    hard_wins = 0
    for seed in SEEDS:
        winner = _play_qomet_game(_qomet_hard(depth=2), EasyAI(seed=seed))
        if winner == "X":
            hard_wins += 1
    print(f"HardAI a gagné {hard_wins}/3 contre EasyAI (Qomet)")
    assert hard_wins >= 2, f"HardAI a gagné {hard_wins}/3 contre EasyAI (Qomet)"


# Qomet : Hard vs Mid

def test_hard_beats_mid_majority_qomet():
    """HardAI gagne au moins 2 parties sur 3 contre MidAI."""
    hard_wins = 0
    for _ in SEEDS:
        winner = _play_qomet_game(
            _qomet_hard(depth=4),
            MidAI(Player("O", "ai", 7)),
            max_plies=QOMET_HARD_MID_PLIES,
        )
        if winner == "X":
            hard_wins += 1
    print(f"HardAI a gagné {hard_wins}/3 contre MidAI (Qomet)")
    assert hard_wins >= 2, f"HardAI a gagné {hard_wins}/3 contre MidAI (Qomet)"


def test_mid_does_not_beat_hard_majority_qomet():
    """MidAI ne gagne pas la majorité contre HardAI (même en jouant X)."""
    mid_wins = 0
    for _ in SEEDS:
        winner = _play_qomet_game(
            MidAI(Player("X", "ai", 7)),
            _qomet_hard(depth=4),
            max_plies=QOMET_HARD_MID_PLIES,
        )
        if winner == "X":
            mid_wins += 1
    print(f"MidAI a gagné {mid_wins}/3 contre HardAI (Qomet)")
    assert mid_wins <= 1, f"MidAI a gagné {mid_wins}/3 contre HardAI (Qomet)"


# Quixo : Mid vs Easy

def test_mid_beats_easy_majority_quixo():
    """MidAI gagne au moins 2 parties sur 3 contre EasyAI."""
    mid_wins = 0
    for seed in SEEDS:
        winner = _play_quixo_game(_quixo_mid("X"), EasyAI(seed=seed))
        if winner == "X":
            mid_wins += 1
    print(f"MidAI a gagné {mid_wins}/3 contre EasyAI (Quixo)")
    assert mid_wins >= 2, f"MidAI a gagné {mid_wins}/3 contre EasyAI (Quixo)"


def test_easy_does_not_beat_mid_majority_quixo():
    """EasyAI ne gagne pas la majorité contre MidAI (même en jouant X)."""
    easy_wins = 0
    for seed in SEEDS:
        winner = _play_quixo_game(EasyAI(seed=seed), _quixo_mid("O"))
        if winner == "X":
            easy_wins += 1
    print(f"EasyAI a gagné {easy_wins}/3 contre MidAI (Quixo)")
    assert easy_wins <= 1, f"EasyAI a gagné {easy_wins}/3 contre MidAI (Quixo)"


# Quixo : Hard vs Easy

def test_hard_beats_easy_majority_quixo():
    """Hard ne perd pas la majorité contre Easy (victoire ou nul)."""
    not_lost = 0
    for seed in SEEDS:
        winner = _play_quixo_game(_quixo_hard(depth=3), EasyAI(seed=seed))
        if winner != "O":
            not_lost += 1
    print(f"HardAI n'a pas perdu {not_lost}/3 parties contre EasyAI (Quixo)")
    assert not_lost >= 2, f"HardAI n'a pas perdu que {not_lost}/3 contre EasyAI (Quixo)"


def test_easy_does_not_beat_hard_majority_quixo():
    """EasyAI ne gagne pas la majorité contre HardAI (même en jouant X)."""
    easy_wins = 0
    for seed in SEEDS:
        winner = _play_quixo_game(EasyAI(seed=seed), _quixo_hard(depth=3))
        if winner == "X":
            easy_wins += 1
    print(f"EasyAI a gagné {easy_wins}/3 contre HardAI (Quixo)")
    assert easy_wins <= 1, f"EasyAI a gagné {easy_wins}/3 contre HardAI (Quixo)"


# Quixo : Hard vs Mid

def test_hard_beats_mid_majority_quixo():
    """Hard ne perd pas la majorité contre Mid (victoire ou nul)."""
    not_lost = 0
    for _ in SEEDS:
        winner = _play_quixo_game(_quixo_hard(depth=3), _quixo_mid("O"))
        if winner != "O":
            not_lost += 1
    print(f"HardAI n'a pas perdu {not_lost}/3 parties contre MidAI (Quixo)")
    assert not_lost >= 2, f"HardAI a perdu {3 - not_lost}/3 contre MidAI (Quixo)"


def test_mid_does_not_beat_hard_majority_quixo():
    """MidAI ne gagne pas la majorité contre HardAI (même en jouant X)."""
    mid_wins = 0
    for _ in SEEDS:
        winner = _play_quixo_game(_quixo_mid("X"), _quixo_hard(depth=3))
        if winner == "X":
            mid_wins += 1
    print(f"MidAI a gagné {mid_wins}/3 contre HardAI (Quixo)")
    assert mid_wins <= 1, f"MidAI a gagné {mid_wins}/3 contre HardAI (Quixo)"
