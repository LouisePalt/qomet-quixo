from dataclasses import dataclass
from typing import Optional
from src.game.board import Board
from src.game.move import Move
from src.game.player import Player
from src.game.qomet_rules import QometRules
from src.game.rules import Rules


@dataclass(frozen=True)
class MoveSnapshot:
    """sauvegarde l'état du jeu avant un coup (pour annuler avec pop_move)"""
    player_turn: int
    status: str
    winner: Optional[str]
    zobrist_hash: Optional[int] = None
    ko_forbidden_signature: Optional[tuple[str, ...]] = None


class GameState:

    def __init__(self, player1: Player, player2: Player, board: Board, player3: Player | None = None, player4: Player | None = None):
        self.board = board
        self.players = [p for p in [player1, player2, player3, player4] if p is not None]
        # siège = position dans la liste ; distingue les coéquipiers (Quixo 4 joueurs)
        for i, p in enumerate(self.players):
            p.seat = i
        # Quixo 4 joueurs en équipes : le coéquipier est l'autre joueur de même
        # couleur. Hors mode équipe (couleurs toutes distinctes) il reste None.
        for p in self.players:
            p.teammate_seat = None
            for q in self.players:
                if q is not p and q.player_color == p.player_color:
                    p.teammate_seat = q.seat
                    break
        self.status = 'running'
        self.player_turn = 0
        self.winner = None
        self.zobrist_hash: Optional[int] = None
        self.ko_forbidden_signature: Optional[tuple[str, ...]] = None

    def _board_signature_after_move(self, rules: Rules, move: Move) -> tuple[str, ...]:
        copied_mv = Move(move.row_start, move.col_start, move.row_end, move.col_end)
        board = self.board.copy()
        players = [
            Player(p.player_color, p.player_type, p.nb_pawn) for p in self.players
        ]
        #on joue la simu sur la copie du joueur courant car apply_move modifie nb_pawn (dépôt -1, sortie/éjection +1) et ne doit jamais toucher l'objet réel
        copie_player = players[self.player_turn]
        rules.apply_move(board, copied_mv, copie_player, players)
        return board.position_signature()

    def is_valid_move(self, rules: Rules, move: Move) -> bool:
        turn = self.players[self.player_turn]
        if not rules.is_valid_move(self.board, move, turn):
            return False
        if self.ko_forbidden_signature is None:
            return True
        return (
            self._board_signature_after_move(rules, move)
            != self.ko_forbidden_signature
        )

    def _update_ko_after_move(self, move: Move, pre_move_signature: tuple[str, ...]) -> None:
        if move.was_jump:
            self.ko_forbidden_signature = pre_move_signature
        else:
            self.ko_forbidden_signature = None

    def init_search_hash(self):
        """calcule le hash Zobrist pour la recherche IA (mis à jour à chaque push/pop)"""
        from src.ai.transposition import board_zobrist_hash

        self.zobrist_hash = board_zobrist_hash(
            self.board,
            self.player_turn,
            self.players[0].nb_pawn,
            self.players[1].nb_pawn,
        )

    def switch_turn(self):
        self.player_turn = (self.player_turn + 1) % len(self.players)

    def apply_move(self, rules: Rules, move: Move) -> tuple[bool, int | None]:
        turn: Player = self.players[self.player_turn]

        # partie terminée : on n'accepte plus aucun coup
        if self.status == 'game_over' or self.winner is not None:
            return False, None

        if not self.is_valid_move(rules, move):
            return False, None

        pre_move_signature = self.board.position_signature()
        rules.apply_move(self.board, move, turn, self.players)
        self._update_ko_after_move(move, pre_move_signature)
        self.winner = rules.get_winner(self.board, turn.player_color)
        if self.winner is None:
            self.switch_turn()
        else:
            self.status = 'game_over'

        return True, self.winner

    def push_move(self, rules: Rules, move: Move) -> MoveSnapshot | None:
        """Applique un mouvement en place pour la recherche; retourne un snapshot pour pop_move."""
        turn: Player = self.players[self.player_turn]

        if not self.is_valid_move(rules, move):
            return None

        saved_hash = self.zobrist_hash
        old_turn = self.player_turn
        old_p0 = self.players[0].nb_pawn
        old_p1 = self.players[1].nb_pawn
        snapshot = MoveSnapshot(
            self.player_turn,
            self.status,
            self.winner,
            saved_hash,
            self.ko_forbidden_signature,
        )
        pre_move_signature = self.board.position_signature()
        rules.apply_move(self.board, move, turn, self.players)
        self._update_ko_after_move(move, pre_move_signature)
        self.winner = rules.get_winner(self.board, turn.player_color)
        if self.winner is None:
            self.switch_turn()
        else:
            self.status = 'game_over'

        if saved_hash is not None:
            self._update_zobrist_after_push(move, turn, old_turn, old_p0, old_p1)

        return snapshot

    def pop_move(self, rules: Rules, move: Move, snapshot: MoveSnapshot) -> None:
        """Annule un mouvement effectué parpush_move."""
        player = self.players[snapshot.player_turn]
        rules.undo_move(self.board, move, player, self.players)
        self.player_turn = snapshot.player_turn
        self.status = snapshot.status
        self.winner = snapshot.winner
        self.ko_forbidden_signature = snapshot.ko_forbidden_signature
        if snapshot.zobrist_hash is not None:
            self.zobrist_hash = snapshot.zobrist_hash

    def _update_zobrist_after_push(self, move: Move, player: Player, old_turn: int, old_p0: int, old_p1: int) -> None:
        #met à jour le hash zobrist après push_move
        from src.ai.transposition import zobrist_flip_cell, zobrist_flip_reserve, zobrist_flip_turn

        h = self.zobrist_hash
        assert h is not None
        idx = 0 if player.player_color == self.players[0].player_color else 1  # 0 ou 1 selon qui joue
        row_s, col_s = move.row_start, move.col_start
        row_e, col_e = move.row_end, move.col_end

        if row_s is None and col_s is None:
            # placement depuis la réserve (pas de case de départ)
            h = zobrist_flip_cell(h, row_e, col_e, self.board.empty, player.player_color)
            old_nb = old_p0 if idx == 0 else old_p1
            h = zobrist_flip_reserve(h, idx, old_nb, self.players[idx].nb_pawn)
        else:
            piece = player.player_color
            h = zobrist_flip_cell(h, row_s, col_s, piece, self.board.empty)  # on vide la case de départ
            if move.was_voluntary_exit:
                old_nb = old_p0 if idx == 0 else old_p1
                h = zobrist_flip_reserve(h, idx, old_nb, self.players[idx].nb_pawn)
            elif move.was_jump:
                if move.was_ejection:
                    #saut avec expulsion
                    h = zobrist_flip_cell(h, row_e, col_e, move.ejected_color, piece)
                else:
                    #saut classique
                    push_row, push_col = QometRules.push_destination(row_s, col_s, row_e, col_e)
                    jumped = self.board.get_cell(push_row, push_col)
                    h = zobrist_flip_cell(h, row_e, col_e, jumped, piece)
                    h = zobrist_flip_cell(h, push_row, push_col, jumped, self.board.empty)
            else:
                #deplacement simple vers case vide
                h = zobrist_flip_cell(h, row_e, col_e, self.board.empty, piece)

            if move.was_ejection and move.ejected_color is not None:
                # l'adversaire récupère une pièce en réserve
                opp_idx = 1 - idx
                opp_old = old_p0 if opp_idx == 0 else old_p1
                h = zobrist_flip_reserve(h, opp_idx, opp_old, self.players[opp_idx].nb_pawn)

        if self.winner is None:
            #partie pas finie : on xor le changement de tour
            h = zobrist_flip_turn(h, old_turn, self.player_turn)
        self.zobrist_hash = h

    def reset(self, player1: Player, player2: Player, player3: Player | None = None, player4: Player | None = None):
        self.board.reset()
        self.__init__(player1, player2, self.board, player3, player4)

    #fonctions necessaires pour l'implementation de l'ia
    def clone(self):
        """Fonction qui sert à cloner l'état du jeu pour l'ia.
        Les joueurs sont aussi clonés pour que les simulations
        de coups (Minimax) ne modifient pas le vrai état du jeu.
        """
        p1 = self.players[0]
        p2 = self.players[1]
        new_p1 = Player(p1.player_color, p1.player_type, p1.nb_pawn)
        new_p2 = Player(p2.player_color, p2.player_type, p2.nb_pawn)
        new_p3 = Player(self.players[2].player_color, self.players[2].player_type, self.players[2].nb_pawn) if len(self.players) > 2 else None
        new_p4 = Player(self.players[3].player_color, self.players[3].player_type, self.players[3].nb_pawn) if len(self.players) > 3 else None
        new_state = GameState(new_p1, new_p2, self.board, new_p3, new_p4)
        new_state.board = self.board.copy()
        new_state.status = self.status
        new_state.player_turn = self.player_turn
        new_state.winner = self.winner
        new_state.zobrist_hash = self.zobrist_hash
        new_state.ko_forbidden_signature = self.ko_forbidden_signature
        return new_state