import math
import time
from typing import Optional
from src.ai.evaluator import Evaluator, QometEvaluator
from src.ai.evaluation import CELL_IMPACT, WIN_SCORE, adjust_win_score
from src.ai.transposition import TranspositionTable, board_zobrist_hash
from src.game.player import Player
from src.game.game_state import GameState
from src.game.move import Move
from src.game.rules import Rules

# Base minimax + alpha-beta partagée par HardAI (via choose_move_advanced). Profondeur passée au constructeur.

class MinimaxAI:
    ORDER_WIN = 10_000 #score victoire immédiate
    ORDER_BLOCK = 8_000 #score blocage victoire adverse
    ORDER_TACTICAL = 500 #score coup tactique (saut ou expulsion)

    def __init__(self, depth: int, evaluator: Optional[Evaluator] = None):
        self.depth = depth
        self.evaluator = evaluator or QometEvaluator() #heurestqiue selon le jeu, qomet par défaut
        self._tt = None #table de transposition (mémoisation)
        self._move_cache = None #éviter de recalculer get_valid_moves sur la même position
        self._search_deadline = None #limite de temps de recherche

    def _find_instant_win(self, state: GameState, rules: Rules, player: Player, moves: list[Move]) -> Optional[Move]:
        my_color = player.player_color
        for move in moves:
            clone = state.clone()
            clone.apply_move(rules, move)
            if rules.get_winner(clone.board, my_color) == my_color:
                return move
        return None

    def _filter_suicide_moves(self, state: GameState, rules: Rules, player: Player, moves: list[Move]) -> list[Move]:
        """filtre les coups qui conduisent à la défaite immédiate"""
        my_color = player.player_color
        safe: list[Move] = []
        for move in moves:
            clone = state.clone()
            clone.apply_move(rules, move)
            winner = rules.get_winner(clone.board, my_color)
            if winner is None or winner == my_color:
                safe.append(move)
        return safe

    @staticmethod
    def _order_moves(moves: list[Move]) -> list[Move]:
        """Fonction qui ordonne les coups à explorer en fonction de leur impact sur le plateau (en utilisant la table CELL_IMPACT) pour améliorer l'efficacité de l'élagage alpha-beta dans l'IA Hard

        CELL_IMPACT est un dictionnaire qui associe à chaque position du plateau un score d'impact, plus le score est élevé, plus la position est stratégique."""
        return sorted(moves, key=lambda m: -CELL_IMPACT.get((m.row_end, m.col_end), 0)) #garde fou pour rendre minimax générique
    
    def choose_move_advanced(self,  game_state: GameState,  rules: Rules,  order_mode: str = "full", use_tt: bool = False, max_time_sec: float | None = None) -> Move | None:
        """fonction qui renvoie le choix de mvmt optimisé: recherche en place, TT et budget temps
        order_mode: si "impact" alors tri rapide sinon "full" = tri contextuel plus coûteux mais plus performant en terme de recherche. par défaut "full"
        use_tt: vrai si on utilise la table de transposition
        max_time_sec: limite de temps de recherche
        """
        current_player = game_state.players[game_state.player_turn]
        valid_moves = rules.get_valid_moves(game_state.board, current_player)
        if not valid_moves:
            return None

        my_color = current_player.player_color
        instant_win = self._find_instant_win(game_state, rules, current_player, valid_moves)
        if instant_win is not None:
            return instant_win
        safe_moves = self._filter_suicide_moves(game_state, rules, current_player, valid_moves)
        if safe_moves:
            valid_moves = safe_moves

        # prep recherche (tt, cache coups, timer)
        if use_tt:
            self._tt = TranspositionTable()
            self._tt.clear()
        else:
            self._tt = None

        self._move_cache = {}
        self._search_deadline = (
            time.perf_counter() + max_time_sec if max_time_sec is not None else None
        )

        working = game_state.clone()
        if use_tt:
            working.init_search_hash()  #zobrist pour tt + cache si Qomet
        ordered_root = self._get_ordered_moves(
            working, rules, current_player, order_mode
        )

        best_move = ordered_root[0]

        # budget temps -> on approfondit petit à petit
        if max_time_sec is not None:
            return self._choose_move_iterative(working, rules, ordered_root, my_color, order_mode, use_tt, best_move)

        best_score = -math.inf
        alpha = -math.inf
        beta = math.inf
        for move in ordered_root:
            score, alpha = self._score_root_move(working, rules, move, my_color, self.depth - 1, alpha, beta, order_mode, use_tt)
            if score > best_score:
                best_score = score
                best_move = move

        self._move_cache = None
        self._search_deadline = None
        return best_move

    def _choose_move_iterative(self, working: GameState, rules: Rules, ordered_root: list[Move], my_color: str, order_mode: str, use_tt: bool, fallback_move: Move) -> Move:
        """Approfondit la recherche jusqu'à self.depth ou jusqu'à épuisement du budget temps."""
        # recherche itérative sur la profondeur tant qu'il reste du temps
        best_move = fallback_move  #si le temps coupe en plein milieu on garde le dernier coup validé
        for search_depth in range(1, self.depth + 1):
            if self._out_of_time():
                break

            depth_best = ordered_root[0]
            depth_score = -math.inf
            alpha = -math.inf
            beta = math.inf

            #on teste chaque coup possible à la racine à cette profondeur
            for move in ordered_root:
                if self._out_of_time():
                    break
                score, alpha = self._score_root_move(working, rules, move, my_color, search_depth - 1, alpha, beta, order_mode, use_tt)
                if score > depth_score:
                    depth_score = score
                    depth_best = move

            if not self._out_of_time():  #profondeur finie sans coupure alors ce résultat est fiable
                best_move = depth_best
                ordered_root = self._prioritize_root_move(ordered_root, depth_best)  # bon coup en premier la prochaine fois

        self._move_cache = None
        self._search_deadline = None
        return best_move


    def _out_of_time(self) -> bool:
        """vérifie si le temps de recherche est écoulé"""
        if self._search_deadline is None:
            return False
        return time.perf_counter() >= self._search_deadline


    @staticmethod
    def _prioritize_root_move(moves: list[Move], best: Move) -> list[Move]:
        """met le meilleur coup en tête

        Comparaison par identité (`is`) et non par égalité : en Quixo 4 joueurs
        deux variantes d'un même coup ne diffèrent que par dot_seat, que Move.__eq__
        ignore. Filtrer par `!=` retirerait les deux variantes au lieu de la seule
        retenue, faisant perdre l'autre orientation entre deux itérations.
        """
        rest = [m for m in moves if m is not best]
        return [best] + rest

    def _score_root_move(self,working: GameState, rules: Rules, move: Move, colour: str, depth_rest: int, alpha: float, beta: float, order_mode: str, use_tt: bool) -> tuple[int, float]:
        # push/pop au lieu de cloner à chaque branche
        snapshot = working.push_move(rules, move)

        if snapshot is None:
            return -math.inf, alpha

        if use_tt:
            score = self._minimax_in_place_with_tt(working, rules, colour, depth_rest, alpha, beta, ply=1, order_mode=order_mode)
        else:
            score = self._minimax_in_place(working, rules, colour, depth_rest, alpha, beta, ply=1, order_mode=order_mode)
       
        working.pop_move(rules, move, snapshot)
        alpha = max(alpha, score)
        return score, alpha


    def _get_ordered_moves( self, state: GameState, rules: Rules, player: Player, order_mode: str) -> list[Move]:
        """ordonne les coups à explorer en fonction de leur impact sur le plateau et leur potentiel à mener à une victoire immédiate ou à bloquer une victoire adverse"""
        moves = self._cached_valid_moves(state, rules, player)
        
        if order_mode == "impact":
            return MinimaxAI._order_moves(moves)
        
        if order_mode == "full":
            return self._order_moves_amelioree(state, moves, rules, player)
        return moves


    def _cached_valid_moves(self, state: GameState, rules: Rules, player: Player) -> list[Move]:
        """evite de recalculer get_valid_moves surune position déjà visitée"""
        if self._move_cache is None or state.zobrist_hash is None:
            return rules.get_valid_moves(state.board, player)

        key = (state.zobrist_hash, player.player_color)
        if key not in self._move_cache:
            self._move_cache[key] = rules.get_valid_moves(state.board, player)
        return self._move_cache[key]

    #_order_moves_amelioree n'est plus statique car elle appelle evaluate()

    def _order_moves_amelioree(self, state: GameState, moves: list[Move], rules: Rules, current_player: Player) -> list[Move]:
        def move_score(move: Move) -> float:
            if not rules.is_valid_move(state.board, move, current_player):
                return -math.inf

            rules.apply_move(state.board, move, current_player, state.players)

            winner = rules.get_winner(state.board, current_player.player_color)
            if winner == current_player.player_color:
                rules.undo_move(state.board, move, current_player, state.players)
                return MinimaxAI.ORDER_WIN

            if winner is not None:
                rules.undo_move(state.board, move, current_player, state.players)
                return -math.inf

            tactical = 0.0
            if move.was_jump or move.was_ejection:
                tactical = MinimaxAI.ORDER_TACTICAL  # saut/expulsion = prioritaire

            score = self.evaluator.evaluate(state, current_player.player_color) + tactical
            score += CELL_IMPACT.get((move.row_end, move.col_end), 0) * 0.01
            rules.undo_move(state.board, move, current_player, state.players)
            return score

        return sorted(moves, key=move_score, reverse=True)

    def _is_terminal(self, state: GameState, rules: Rules, my_color: str, ply: int) -> int | None:
        # victoire/défaite avec bonus selon la profondeur (moins de coups = mieux)
        if state.status == "game_over" and state.winner is not None:
            raw = WIN_SCORE if state.winner == my_color else -WIN_SCORE
            return adjust_win_score(raw, ply)

        score = self.evaluator.evaluate(state, my_color)
        if abs(score) >= WIN_SCORE:
            return adjust_win_score(score, ply)
        return None

    def _leaf_score(self, state: GameState, my_color: str, rules: Rules, ply: int) -> int:
        terminal = self._is_terminal(state, rules, my_color, ply)
        if terminal is not None:
            return terminal
        return self.evaluator.evaluate(state, my_color)

    def _finalize_score(self, value: float, state: GameState, my_color: str, rules: Rules, ply: int) -> int:
        if math.isfinite(value):
            return int(value)
        return self._leaf_score(state, my_color, rules, ply)

    def _state_hash(self, state: GameState) -> int:
        if state.zobrist_hash is not None:
            return state.zobrist_hash
        # fallback si pas encore initialisé
        return board_zobrist_hash(
            state.board,
            state.player_turn,
            state.players[0].nb_pawn,
            state.players[1].nb_pawn,
        )

    def _minimax_in_place(self, state: GameState, rules: Rules, my_color: str, depth: int, alpha: float, beta: float, ply: int, order_mode: str) -> int:
        # minimax + alpha-beta sans table de transposition (push/pop sur le même état)
        if self._out_of_time():
            return self._leaf_score(state, my_color, rules, ply)

        terminal = self._is_terminal(state, rules, my_color, ply)
        if terminal is not None:
            return terminal

        if depth <= 0:
            return self._leaf_score(state, my_color, rules, ply)

        current_player = state.players[state.player_turn]
        valid_moves = self._get_ordered_moves(state, rules, current_player, order_mode)
        if not valid_moves:
            return self._leaf_score(state, my_color, rules, ply)

        is_maximizing = current_player.player_color == my_color

        if is_maximizing:  # notre tour
            value = -math.inf
            for move in valid_moves:
                if self._out_of_time():
                    break
                snapshot = state.push_move(rules, move)
                if snapshot is None:
                    continue
                child = self._minimax_in_place(state, rules, my_color, depth - 1, alpha, beta, ply + 1, order_mode)
                state.pop_move(rules, move, snapshot)
                value = max(value, child)
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return self._finalize_score(value, state, my_color, rules, ply)

        # tour adverse : il minimise notre score
        value = math.inf
        for move in valid_moves:
            if self._out_of_time():
                break
            snapshot = state.push_move(rules, move)
            if snapshot is None:
                continue
            child = self._minimax_in_place(state, rules, my_color, depth - 1, alpha, beta, ply + 1, order_mode)
            state.pop_move(rules, move, snapshot)
            value = min(value, child)
            beta = min(beta, value)
            if beta <= alpha:
                break
        return self._finalize_score(value, state, my_color, rules, ply)

    def _minimax_in_place_with_tt(self, state: GameState, rules: Rules, my_color: str, depth: int, alpha: float, beta: float, ply: int, order_mode: str) -> int:
        if self._out_of_time():  # si le temps s'est écoulé on note la position et on sort
            return self._leaf_score(state, my_color, rules, ply)

        assert self._tt is not None
        key = self._state_hash(state)  #id de la position (zobrist)
        cached = self._tt.lookup(key, depth, alpha, beta)
        if cached is not None:  # déjà calculé
            return cached

        terminal = self._is_terminal(state, rules, my_color, ply) #si coup terminal (victoire ou défaite)
        if terminal is not None:
            self._tt.store(key, depth, terminal, TranspositionTable.EXACT)
            return terminal

        if depth <= 0:
            score = self._leaf_score(state, my_color, rules, ply)
            self._tt.store(key, depth, score, TranspositionTable.EXACT)
            return score

        current_player = state.players[state.player_turn]
        valid_moves = self._get_ordered_moves(state, rules, current_player, order_mode)
        if not valid_moves:  #plus de coup possible
            score = self._leaf_score(state, my_color, rules, ply)
            self._tt.store(key, depth, score, TranspositionTable.EXACT)
            return score

        is_maximizing = current_player.player_color == my_color
        orig_alpha = alpha  #on garde alpha au départ pour savoir si on a élagué

        if is_maximizing:  #si c'est notre tour on maximise le score
            value = -math.inf
            for move in valid_moves:
                snapshot = state.push_move(rules, move)
                if snapshot is None:
                    continue
                child = self._minimax_in_place_with_tt(state, rules, my_color, depth - 1, alpha, beta, ply + 1, order_mode)
                state.pop_move(rules, move, snapshot)  #on remet le plateau comme avant
                value = max(value, child)
                alpha = max(alpha, value)
                if alpha >= beta:  #élagage car l'adversaire ne choisira pas cette branche
                    break
        else:  
            value = math.inf
            for move in valid_moves:
                snapshot = state.push_move(rules, move)
                if snapshot is None:
                    continue
                child = self._minimax_in_place_with_tt(state, rules, my_color, depth - 1, alpha, beta, ply + 1, order_mode)
                state.pop_move(rules, move, snapshot)
                value = min(value, child)
                beta = min(beta, value)
                if beta <= alpha:
                    break

        value = self._finalize_score(value, state, my_color, rules, ply)
        #on dit à la tt si le score est exact ou une borne si la recherche a été coupée 
        if value <= orig_alpha:
            flag = TranspositionTable.UPPER  #score trop bas branche élaguée coté max
        elif value >= beta:
            flag = TranspositionTable.LOWER  #score trop haut branche élaguée coté min
        else:
            flag = TranspositionTable.EXACT
        self._tt.store(key, depth, value, flag)
        return value