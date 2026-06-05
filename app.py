from typing import Literal

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src.ai.easy_ai import EasyAI
from src.ai.hard_ai import HardAI
from src.game.board import Board
from src.ai.mid_ai import MidAI
from src.game.player import Player
from src.game.move import Move
from src.game.qomet_rules import QometRules
from src.game.quixo_rules import QuixoRules
from src.game.game_state import GameState, MoveSnapshot
from src.ai.evaluator import QometEvaluator, QuixoEvaluator

app = FastAPI()

COLORS = ["X", "O", "A", "B"]

def new_board() -> Board:
    return Board(7, QometRules.VALID_CELLS)

def new_quixo_board() -> Board:
    return Board(5, QuixoRules.VALID_CELLS, initial_value=QuixoRules.NEUTRAL)

# configuration CORS pour permettre les requetes depuis le front (localhost:5173)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

player1 = Player("X", "human", 7)
player2 = Player("O", "human", 7)
player3 = None
player4 = None
game = GameState(player1, player2, new_board())
rules = QometRules()
# Historique des coups joués (coup + snapshot avant le coup) pour l'annulation (/undo).
history: list[tuple[Move, MoveSnapshot]] = []


def record_and_apply(move: Move):
    """Applique un coup et, s'il est valide, l'empile dans l'historique d'annulation."""
    snapshot = MoveSnapshot(game.player_turn, game.status, game.winner, None, game.ko_forbidden_signature)
    valid, winner = game.apply_move(rules, move)
    if valid:
        history.append((move, snapshot))
    return valid, winner

class StartRequest(BaseModel):
    player1_type: Literal["human", "ai_easy", "ai_mid", "ai_hard"]
    player2_type: Literal["human", "ai_easy", "ai_mid", "ai_hard"]
    player3_type: Literal["human", "ai_easy", "ai_mid", "ai_hard"] | None = None
    player4_type: Literal["human", "ai_easy", "ai_mid", "ai_hard"] | None = None
    game: Literal["qomet", "quixo"] = "qomet"
    first_player: int = 0

class MoveRequest(BaseModel):
    row_start: int | None
    col_start: int | None
    row_end: int
    col_end: int
    dot_to: int | None = None # Quixo 4 j. : siège du coéquipier vers qui orienter le point
    play_ai: bool = True # False = on n'enchaîne PAS les IA (le front les anime via /ai_step)


def get_ai(player_type: str, player: Player, rules):#rules serviront à savoir quel jeu
    quixo = isinstance(rules, QuixoRules)
    if quixo :
        evaluator = QuixoEvaluator()
    else:
        evaluator = QometEvaluator()
    
    if player_type == "ai_easy":
        return EasyAI()

    if player_type == "ai_mid":
        if quixo:
            return MidAI(player, evaluator=evaluator)
        return MidAI(player)

    if player_type == "ai_hard":
        if quixo:
            return HardAI(evaluator=evaluator, use_tt=False, order_mode="full", max_time_sec=2.0)
            
        return HardAI(evaluator=evaluator)
    return None

@app.post("/start")
def start_game(request: StartRequest):
    global player1, player2, player3, player4, game, rules
    history.clear()

    if request.game == "quixo":
        nb_pawn = 0
        board = new_quixo_board()
        rules = QuixoRules()
        colors = ["X", "O", "X", "O"] # Quixo 4 joueurs = 2 équipes de 2 (symboles partagés)
    else:
        nb_pawn = 7  # règle officielle Qomet : 7 étoiles par joueur
        board = new_board()
        rules = QometRules()
        colors = COLORS  # Qomet : comportement inchangé (équipe)

    player1 = Player(colors[0], request.player1_type, nb_pawn)
    player2 = Player(colors[1], request.player2_type, nb_pawn)
    if request.player3_type and request.player4_type:
        player3 = Player(colors[2], request.player3_type, nb_pawn)
        player4 = Player(colors[3], request.player4_type, nb_pawn)
    else:
        player3 = None
        player4 = None
    game = GameState(player1, player2, board, player3, player4)
    game.player_turn = request.first_player

    return {
        "status": game.status,
        "player_turn": game.player_turn,
        "board": game.board.grid,
        "dots": game.board.dots
    }

@app.post("/move")
def play_move(request: MoveRequest):
    move = Move(request.row_start, request.col_start, request.row_end, request.col_end)
    # Quixo 4 joueurs : orientation du point (uniquement vers un coéquipier ; sinon soi-même)
    current = game.players[game.player_turn]
    teammates = [p.seat for p in game.players if p.player_color == current.player_color]
    move.dot_seat = request.dot_to if request.dot_to in teammates else current.seat
    valid, winner = record_and_apply(move)
    if not valid:
        return {
            "valid": False,
            "board": game.board.grid,
            "dots": game.board.dots,
            "board_after_human": game.board.grid,
            "dots_after_human": game.board.dots,
            "player_turn": game.player_turn,
            "status": game.status,
            "winner": winner,
        }

    # Snapshot de l' état du plateau après le coup du joueur humain, avant que l'ia joue
    board_after_human = [row[:] for row in game.board.grid]
    dots_after_human = [row[:] for row in game.board.dots]

    # play_ai=False : on s'arrête après le coup humain ; le front animera chaque
    # coup d'IA en appelant /ai_step (qui renvoie le coup joué).
    if request.play_ai:
        skips = 0
        while game.status == 'running' and "ai" in game.players[game.player_turn].player_type:
            current = game.players[game.player_turn]
            ai = get_ai(current.player_type, current, rules)
            ai_move = ai.choose_move(game, rules)
            if ai_move is None:
                # aucun coup possible -> ce joueur passe (règle Quixo 4 joueurs)
                game.switch_turn()
                skips += 1
                if skips >= len(game.players):
                    break
                continue
            skips = 0
            valid, winner = record_and_apply(ai_move)

    return {
        "valid": valid,
        "board": game.board.grid,
        "dots": game.board.dots,
        "board_after_human": board_after_human,
        "dots_after_human": dots_after_human,
        "player_turn": game.player_turn,
        "status": game.status,
        "winner": winner,
    }

@app.post("/autoplay")
def autoplay():
    """Fait jouer les IA tant que c'est à une IA de jouer, sans coup humain.

    - Partie 100% IA : déroule toute la partie d'un coup et renvoie le gagnant.
    - Partie avec humain : avance jusqu'à ce que ce soit (de nouveau) à un humain
      de jouer, puis s'arrête (le front rappelle /autoplay après chaque coup humain
      s'il le souhaite).
    """
    winner = game.winner
    skips = 0
    while game.status == 'running' and "ai" in game.players[game.player_turn].player_type:
        current = game.players[game.player_turn]
        ai = get_ai(current.player_type, current, rules)
        ai_move = ai.choose_move(game, rules)
        if ai_move is None:
            # aucun coup possible -> ce joueur passe (règle Quixo 4 joueurs)
            game.switch_turn()
            skips += 1
            if skips >= len(game.players):
                break
            continue
        skips = 0
        _, winner = game.apply_move(rules, ai_move)

    return {
        "board": game.board.grid,
        "dots": game.board.dots,
        "player_turn": game.player_turn,
        "status": game.status,
        "winner": game.winner,
    }

@app.post("/ai_step")
def ai_step():
    """Joue UN SEUL coup d'IA (si c'est au tour d'une IA et que la partie tourne).

    Permet au front d'ANIMER une partie IA vs IA : il appelle /ai_step en boucle
    (avec un petit délai entre chaque) tant que `status == "running"` et qu'une IA
    doit jouer. Renvoie le coup joué (pour animer le glissement) + le plateau résultant.
    """
    # Pas au tour d'une IA (humain) ou partie finie -> on ne joue rien.
    if game.status != "running" or "ai" not in game.players[game.player_turn].player_type:
        return {
            "played": False,
            "board": game.board.grid,
            "dots": game.board.dots,
            "player_turn": game.player_turn,
            "status": game.status,
            "winner": game.winner,
        }

    current = game.players[game.player_turn]
    seat = current.seat
    ai = get_ai(current.player_type, current, rules)
    ai_move = ai.choose_move(game, rules)

    if ai_move is None:
        # aucun coup possible -> ce joueur passe (règle Quixo 4 joueurs)
        game.switch_turn()
        return {
            "played": False,
            "passed": True,
            "seat": seat,
            "board": game.board.grid,
            "dots": game.board.dots,
            "player_turn": game.player_turn,
            "status": game.status,
            "winner": game.winner,
        }

    _, winner = record_and_apply(ai_move)
    return {
        "played": True,
        "seat": seat,
        "move": {
            "row_start": ai_move.row_start,
            "col_start": ai_move.col_start,
            "row_end": ai_move.row_end,
            "col_end": ai_move.col_end,
        },
        "board": game.board.grid,
        "dots": game.board.dots,
        "player_turn": game.player_turn,
        "status": game.status,
        "winner": game.winner,
    }

@app.get("/board")
def get_board():
    return game.board.grid

@app.get("/status")
def get_status():
    return {
        "status": game.status,
        "player_turn": game.player_turn,
        "winner": game.winner
    }

@app.get("/state")
def get_state():
    """État complet de la partie en cours (pour reprendre après un refresh)."""
    return {
        "board": game.board.grid,
        "dots": game.board.dots,
        "player_turn": game.player_turn,
        "status": game.status,
        "winner": game.winner,
    }

@app.post("/reset")
def reset_game():
    game.reset(player1, player2, player3, player4)
    return {"status": game.status}

@app.get("/valid_moves")
def get_valid_moves():
    current_player = game.players[game.player_turn]
    moves = rules.get_valid_moves(game.board, current_player)
    return [
        {"row_start": m.row_start, "col_start": m.col_start, "row_end": m.row_end, "col_end": m.col_end}
        for m in moves
    ]

@app.post("/undo")
def undo():
    """Annule le dernier coup enregistré (humain ou IA) et restaure l'état précédent."""
    if not history:
        return {
            "valid": False,
            "board": game.board.grid,
            "dots": game.board.dots,
            "player_turn": game.player_turn,
            "status": game.status,
            "winner": game.winner,
        }
    move, snapshot = history.pop()
    game.pop_move(rules, move, snapshot)
    return {
        "valid": True,
        "board": game.board.grid,
        "dots": game.board.dots,
        "player_turn": game.player_turn,
        "status": game.status,
        "winner": game.winner,
    }