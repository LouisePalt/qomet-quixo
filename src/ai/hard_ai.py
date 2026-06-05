from src.ai.base_ai import BaseAI
from src.ai.minimax_ai import MinimaxAI
from src.game.game_state import GameState
from src.game.move import Move
from src.game.rules import Rules
from src.ai.evaluator import Evaluator
from typing import Optional


class HardAI(MinimaxAI, BaseAI):
    def __init__(self, depth: int = 5, max_time_sec: float = 2.0, evaluator: Optional[Evaluator] = None, use_tt : bool = True, order_mode: str = "impact"):
        #impact pour Qomet, full Quixo - app.get_ai qui passe le paramètre
        super().__init__(depth, evaluator)
        self.max_time_sec = max_time_sec
        self.use_tt = use_tt
        self.order_mode = order_mode

    #on a passé les parametres au constructeur pour ne rien avoir en dur dans les appels de fonctions
    def choose_move(self, game_state: GameState, rules: Rules) -> Move | None:
        return self.choose_move_advanced(game_state, rules, order_mode=self.order_mode, use_tt=self.use_tt, max_time_sec=self.max_time_sec)