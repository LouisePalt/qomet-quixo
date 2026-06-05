from abc import ABC, abstractmethod

from src.game.board import Board
from src.game.move import Move
from src.game.player import Player


class Rules(ABC):

    @abstractmethod
    def is_valid_move(self, board: Board, move: Move, player: Player) -> bool:
        ...

    @abstractmethod
    def apply_move(self, board: Board, move: Move, player: Player, players: list = None) -> bool:
        ...

    @abstractmethod
    def get_winner(self, board: Board, last_player_color: str) -> str | None:
        ...

    @abstractmethod
    def get_valid_moves(self, board: Board, player: Player) -> list[Move]:
        ...

    @abstractmethod
    def undo_move(self, board: Board, move: Move, player: Player, players: list = None) -> bool:
        ...