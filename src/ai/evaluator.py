from abc import ABC, abstractmethod

from src.ai import evaluation
from src.game.game_state import GameState
from src.game.quixo_rules import QuixoRules


class Evaluator(ABC):
    """Heuristique d'évaluation propre à un jeu.

    Le moteur minimax (MinimaxAI) est générique : il délègue à un Evaluator le calcul du score d'une position du point de vue d'une couleur donnée.
    Chaque jeu (Qomet, Quixo, ...) fournit sa propre implémentation

    WIN_SCORE est la magnitude d'un score terminal (victoire/défaite) ; elle est partagée entre les jeux pour que les comparaisons 'abs(score) >= WIN_SCORE' du moteur restent valables quel que soit l'évaluateur.
    """

    WIN_SCORE: int = evaluation.WIN_SCORE

    @abstractmethod
    def evaluate(self, state: GameState, my_color: str) -> int:
        """Score de la position du point de vue de my_color"""
        ...


class QometEvaluator(Evaluator):
    """Évaluation de Qomet via evaluate_mid_style (feuilles minimax HardAI)
    Diffère de MidAI.evaluate_move : pas de bonus cases stratégiques ni saut/éjection
    """

    WIN_SCORE = evaluation.WIN_SCORE

    def evaluate(self, state: GameState, my_color: str) -> int:
        return evaluation.evaluate_mid_style(state, my_color)


class QuixoEvaluator(Evaluator):
    """Évaluation de Quixo, fondée sur les 12 lignes gagnantes (5 lignes, 5 colonnes, 2 diagonales).

    Pour chaque couleur, on cumule un poids croissant selon le nombre de ses pièces
    présentes sur chaque ligne (concentrer ses pièces = se rapprocher de la victoire).

    Le score est *paranoïaque* : du point de vue de ma couleur, on retranche le
    meilleur score adverse. Le moteur minimax 2-joueurs existant joue ainsi
    correctement aussi bien à 2 qu'à 4 joueurs (à chaque tour adverse il minimise
    mon score, ce qui revient à supposer tous les autres ligués contre moi).
    """

    WIN_SCORE = evaluation.WIN_SCORE
    SIZE = 5
    # pénalité par ligne où un adversaire a 4 pièces et le 5e trou n'est pas bloqué par l'IA
    NEAR_WIN_PENALTY = 2000
    # poids selon le nombre de pièces d'une couleur sur une ligne (SIZE pièces = victoire)
    _COUNT_WEIGHT = {0: 0, 1: 1, 2: 5, 3: 25, 4: 120}
    # chaque ligne = (row, col, d_row, d_col) parcourue sur SIZE cases
    _LINE_SPECS = (
        (0, 0, 0, 1), (1, 0, 0, 1), (2, 0, 0, 1), (3, 0, 0, 1), (4, 0, 0, 1),
        (0, 0, 1, 0), (0, 1, 1, 0), (0, 2, 1, 0), (0, 3, 1, 0), (0, 4, 1, 0),
        (0, 0, 1, 1), (0, 4, 1, -1),
    )

    def __init__(self):
        # on précalcule les coordonnées des cases de chaque ligne une fois pour toutes
        self._lines = [
            tuple((r + dr * i, c + dc * i) for i in range(self.SIZE))
            for (r, c, dr, dc) in self._LINE_SPECS
        ]

    def _scores_and_wins(self, board) -> tuple[dict[str, int], set[str]]:
        """Score heuristique cumulé par couleur + couleurs qui complètent une ligne (victoire)."""
        scores: dict[str, int] = {}
        wins: set[str] = set()
        for line in self._lines:
            counts: dict[str, int] = {}
            for (r, c) in line:
                if not board.is_inside(r, c):
                    continue
                value = board.get_cell(r, c)
                counts[value] = counts.get(value, 0) + 1
            for color, n in counts.items():
                if color == QuixoRules.NEUTRAL or color == board.empty:
                    continue
                if n == self.SIZE:
                    wins.add(color)
                scores[color] = scores.get(color, 0) + self._COUNT_WEIGHT.get(n, 0)
        return scores, wins

    def _near_win_penalty(self, board, my_color: str, opp_colors: list[str]) -> int:
        """penalise chaque ligne où un adversaire a 4 pièces sans être bloqué par l'ia"""
        penalty = 0
        for line in self._lines:
            cells = [
                board.get_cell(r, c)
                for (r, c) in line
                if board.is_inside(r, c)
            ]
            if len(cells) != self.SIZE:
                continue
            for opp_color in opp_colors:
                opp_count = sum(1 for value in cells if value == opp_color)
                if opp_count != 4:
                    continue
                non_opp = [value for value in cells if value != opp_color]
                if len(non_opp) == 1 and non_opp[0] == my_color:
                    continue
                penalty += self.NEAR_WIN_PENALTY
        return penalty

    def _positional_score(self, state: GameState, my_color: str) -> int:
        scores, wins = self._scores_and_wins(state.board)
        opp_colors = [p.player_color for p in state.players if p.player_color != my_color]

        # terminal : une ligne adverse complète me fait perdre ; ma ligne complète me fait gagner
        if any(color in wins for color in opp_colors):
            return -self.WIN_SCORE
        if my_color in wins:
            return self.WIN_SCORE

        my_score = scores.get(my_color, 0)
        best_opp = max((scores.get(color, 0) for color in opp_colors), default=0)
        base = my_score - best_opp
        return base - self._near_win_penalty(state.board, my_color, opp_colors)

    def evaluate(self, state: GameState, my_color: str) -> int:
        return self._positional_score(state, my_color)
