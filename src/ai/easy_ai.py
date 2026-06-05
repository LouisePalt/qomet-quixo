import random

from src.ai.base_ai import BaseAI
from src.game.move import Move
from src.game.rules import Rules
from src.game.game_state import GameState


class EasyAI(BaseAI):
    def __init__(self, seed: int | None = None):
        self._random = random.Random(seed)

    def choose_move(self, game_state: GameState, rules: Rules) -> Move | None:
        current_player = game_state.players[game_state.player_turn]
        valid_moves = rules.get_valid_moves(game_state.board, current_player)

        if not valid_moves:
            return None

        return self._random.choice(valid_moves)