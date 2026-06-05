import math
import random
from typing import Optional

from src.ai.base_ai import BaseAI
from src.ai.evaluation import _count_potentiel_squares, _is_critical_danger
from src.game.qomet_rules import QometRules
from src.game.game_state import GameState
from src.game.move import Move
from src.game.player import Player
from src.game.rules import Rules
from src.ai.evaluator import Evaluator


#remplacé par algo glouton pour suivre le rapport 2
class MidAI(BaseAI):
    #dict des cases stratégiques avec leur bonus de score associé
    STRATEGIC_CELLS = {
        (3, 3): 12,
        (2, 2): 2, (2, 3): 2, (2, 4): 2,
        (3, 2): 2, (3, 4): 2,
        (4, 2): 2, (4, 3): 2, (4, 4): 2,
        (3, 1): 2, (3, 5): 2,
        (1, 3): 2, (5, 3): 2,
        (1, 1): 2, (5, 5): 2,
        (1, 5): 2, (5, 1): 2,
        (0, 0): 2, (0, 3): 2, (0, 6): 2,
        (3, 0): 2, (3, 6): 2,
        (6, 0): 2, (6, 3): 2, (6, 6): 2,
    }

    def __init__(self, joueur: Player, evaluator: Optional[Evaluator] = None):
        super().__init__()
        self.joueur = joueur
        self.evaluator = evaluator

    def _acting_player(self, game_state: GameState) -> Player:
        # On retrouve le joueur par son SIÈGE (unique) et non par sa couleur :
        # en Quixo 4 joueurs, deux coéquipiers partagent la même couleur, donc
        # un match par couleur renverrait le mauvais joueur (et des coups illégaux).
        for p in game_state.players:
            if p.seat is not None and p.seat == self.joueur.seat:
                return p
        return game_state.players[game_state.player_turn]

    def choose_move(self, game_state : GameState, rules : Rules) -> Optional[Move]:
        """Choisit le coup suivant (direct sans profonduer) qui maximise le score"""
        player = self._acting_player(game_state)
        valid_moves = rules.get_valid_moves(game_state.board, player)
        if not valid_moves:
            return None

        best_score = -math.inf
        best_moves: list[Move] = []

        for move in valid_moves:
            clone = game_state.clone()
            clone.apply_move(rules, move)

            if self.evaluator is not None:
                score = self.evaluator.evaluate(clone, player.player_color)
            else:
                # On évalue toujours du point de vue de notre joueur (player), pas de clone.player_turn : après apply_move le tour a changé, donc re-dériver le joueur ici renverrait l'adversaire (et inverserait toute l'évaluation)
                score = self.evaluate_move(clone, move, player)

            if score > best_score:
                best_score = score
                best_moves = [move]
            elif score == best_score:
                best_moves.append(move)

        return random.choice(best_moves) if best_moves else None

    def evaluate_move(self, game_state : GameState, move : Move, player : Player) -> int:
        """Évalue un coup après simulation (chemin MidAI sans Evaluator externe).

        Proche de evaluation.evaluate_mid_style (carrés potentiels, danger critique)
        mais volontairement enrichi pour le choix 1-ply de MidAI :
        - STRATEGIC_CELLS : bonus de placement en début de partie (absent de evaluate_mid_style)
        - bonus saut (+4) / éjection (+8) selon move.was_jump (HardAI ne les voit pas ici)
        HardAI utilise QometEvaluator → evaluate_mid_style ; ne pas fusionner sans tests.
        """
        #identifier l'adversaire
        if player.player_color == game_state.players[0].player_color:
            advers = game_state.players[1]
        else:
            advers = game_state.players[0]

        #victoire immédiate
        rules = QometRules()
        winner = rules.get_winner(game_state.board, player.player_color)
        if winner == player.player_color:
            return 10000
        
        my_score = _count_potentiel_squares(game_state.board, player.player_color)
        adv_score = _count_potentiel_squares(game_state.board, advers.player_color)

        #danger
        if _is_critical_danger(game_state.board, advers.player_color):
            score = my_score - adv_score * 3  #bloquer au lieu d'attaquer
        else:
            score = my_score - adv_score

        #bonus pour les coups stratégiques - que au debut
        if move.row_start is None and move.col_start is None:
            score += self.STRATEGIC_CELLS.get((move.row_end, move.col_end), 0)

        #bonus pour les éjections et sauts
        if move.was_jump:
            if move.was_ejection:
                score += 8
            else:
                score += 4

        return score
