from abc import ABC, abstractmethod

from src.game.game_state import GameState
from src.game.move import Move
from src.game.rules import Rules


class BaseAI(ABC):
    """Interface commune à toutes les IA du jeu.
    Chaque IA doit implémenter `choose_move`, qui renvoie un Move
    valide pour le joueur courant, ou None si aucun coup n'est possible.
    """

    @abstractmethod
    def choose_move(self, game_state: GameState, rules: Rules) -> Move | None:
        ...
