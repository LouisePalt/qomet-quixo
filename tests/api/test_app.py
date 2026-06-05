import pytest
from fastapi.testclient import TestClient

from app import app


@pytest.fixture
def client():
    """Client neuf + remise à zéro de la partie avant chaque test"""
    c = TestClient(app)
    c.post("/start", json={"player1_type": "human", "player2_type": "human"})
    return c


# test de /start

def test_start_human_vs_human(client):
    response = client.post("/start", json={"player1_type": "human", "player2_type": "human"})
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "running"
    assert body["player_turn"] == 0
    assert len(body["board"]) == 7
    assert all(len(row) == 7 for row in body["board"])
    assert all(cell == "." for row in body["board"] for cell in row)


def test_start_with_ai_easy(client):
    response = client.post("/start", json={"player1_type": "human", "player2_type": "ai_easy"})
    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_start_with_ai_hard(client):
    response = client.post("/start", json={"player1_type": "ai_hard", "player2_type": "human"})
    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_start_with_ai_mid(client):
    response = client.post("/start", json={"player1_type": "human", "player2_type": "ai_mid"})
    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_start_rejects_invalid_player_type(client):
    response = client.post("/start", json={"player1_type": "wizard", "player2_type": "human"})
    assert response.status_code == 422


# test de /move (humain vs humain)

def test_move_valid_placement_updates_board(client):
    response = client.post("/move", json={"row_start": None, "col_start": None, "row_end": 3, "col_end": 3})
    assert response.status_code == 200
    body = response.json()
    assert body["valid"] is True
    assert body["board"][3][3] == "X"
    assert body["player_turn"] == 1
    assert body["status"] == "running"
    assert body["winner"] is None


def test_move_invalid_placement_does_not_update_board(client):
    # (0, 1) n'est pas une case valide sur le plateau en étoile
    response = client.post("/move", json={"row_start": None, "col_start": None, "row_end": 0, "col_end": 1})
    assert response.status_code == 200
    body = response.json()
    assert body["valid"] is False
    assert body["board"][0][1] == "."
    assert body["player_turn"] == 0  # le tour n'a pas changé


def test_move_winning_completes_game(client):
    # on prépare manuellement un carré 2x2 de X avec un coin manquant
    client.post("/move", json={"row_start": None, "col_start": None, "row_end": 2, "col_end": 2})  # X(2,2)
    client.post("/move", json={"row_start": None, "col_start": None, "row_end": 5, "col_end": 1})  # O(5,1) (ailleurs)
    client.post("/move", json={"row_start": None, "col_start": None, "row_end": 2, "col_end": 3})  # X(2,3)
    client.post("/move", json={"row_start": None, "col_start": None, "row_end": 5, "col_end": 5})  # O(5,5)
    client.post("/move", json={"row_start": None, "col_start": None, "row_end": 3, "col_end": 2})  # X(3,2)
    client.post("/move", json={"row_start": None, "col_start": None, "row_end": 6, "col_end": 0})  # O(6,0)
    response = client.post("/move", json={"row_start": None, "col_start": None, "row_end": 3, "col_end": 3})  # X(3,3)
    body = response.json()
    assert body["valid"] is True
    assert body["winner"] == "X"
    assert body["status"] == "game_over"


def test_move_jump():
    c = TestClient(app)
    c.post("/start", json={"player1_type": "human", "player2_type": "human"})
    c.post("/move", json={"row_start": None, "col_start": None, "row_end": 3, "col_end": 3})  # X(3,3)
    c.post("/move", json={"row_start": None, "col_start": None, "row_end": 3, "col_end": 4})  # O(3,4)
    # X(3,3) saute O(3,4) : X arrive sur (3,4), O poussé vers (3,5)
    response = c.post("/move", json={"row_start": 3, "col_start": 3, "row_end": 3, "col_end": 4})
    body = response.json()
    assert body["valid"] is True
    assert body["board"][3][3] == "."
    assert body["board"][3][4] == "X"
    assert body["board"][3][5] == "O"


def test_move_ejection_off_board():
    c = TestClient(app)
    c.post("/start", json={"player1_type": "human", "player2_type": "human"})
    c.post("/move", json={"row_start": None, "col_start": None, "row_end": 3, "col_end": 1})  # X(3,1)
    c.post("/move", json={"row_start": None, "col_start": None, "row_end": 3, "col_end": 0})  # O(3,0)
    # X(3,1) pousse O(3,0) hors du plateau
    response = c.post("/move", json={"row_start": 3, "col_start": 1, "row_end": 3, "col_end": 0})
    body = response.json()
    assert body["valid"] is True
    assert body["board"][3][0] == "X"
    assert body["board"][3][1] == "."
    # O expulsé : plus aucun O sur le plateau
    assert sum(row.count("O") for row in body["board"]) == 0


#test de /move avec IA

def test_move_with_ai_easy_auto_plays():
    c = TestClient(app)
    c.post("/start", json={"player1_type": "human", "player2_type": "ai_easy"})
    response = c.post("/move", json={"row_start": None, "col_start": None, "row_end": 3, "col_end": 3})
    body = response.json()
    assert body["valid"] is True
    #après humain + IA c'est à nouveau au tour du humain
    assert body["player_turn"] == 0
    #l'IA a placé exactement un O quelque part
    flat = [cell for row in body["board"] for cell in row]
    assert flat.count("X") == 1
    assert flat.count("O") == 1


def test_move_with_ai_mid_auto_plays():
    c = TestClient(app)
    c.post("/start", json={"player1_type": "human", "player2_type": "ai_mid"})
    response = c.post("/move", json={"row_start": None, "col_start": None, "row_end": 3, "col_end": 3})
    body = response.json()
    assert response.status_code == 200
    assert body["valid"] is True
    flat = [cell for row in body["board"] for cell in row]
    assert flat.count("X") == 1
    assert flat.count("O") == 1


def test_move_with_ai_hard_auto_plays():
    c = TestClient(app)
    c.post("/start", json={"player1_type": "human", "player2_type": "ai_hard"})
    response = c.post("/move", json={"row_start": None, "col_start": None, "row_end": 3, "col_end": 3})
    body = response.json()
    assert body["valid"] is True
    flat = [cell for row in body["board"] for cell in row]
    assert flat.count("X") == 1
    assert flat.count("O") == 1


def test_invalid_human_move_does_not_trigger_ai():
    c = TestClient(app)
    c.post("/start", json={"player1_type": "human", "player2_type": "ai_easy"})
    response = c.post("/move", json={"row_start": None, "col_start": None, "row_end": 0, "col_end": 1})
    body = response.json()
    assert body["valid"] is False
    flat = [cell for row in body["board"] for cell in row]
    assert flat.count("O") == 0  #l'IA n'a pas joué


# test de /board et /status

def test_get_board_after_move(client):
    client.post("/move", json={"row_start": None, "col_start": None, "row_end": 3, "col_end": 3})
    board = client.get("/board").json()
    assert board[3][3] == "X"


def test_get_status_after_start(client):
    body = client.get("/status").json()
    assert body["status"] == "running"
    assert body["player_turn"] == 0
    assert body["winner"] is None


# test de /reset

def test_reset_clears_board(client):
    client.post("/move", json={"row_start": None, "col_start": None, "row_end": 3, "col_end": 3})
    response = client.post("/reset")
    assert response.status_code == 200
    assert response.json()["status"] == "running"
    board = client.get("/board").json()
    assert board[3][3] == "."


# test de /autoplay

def test_autoplay_does_nothing_on_human_turn(client):
    """Au tour d'un humain, /autoplay ne joue rien (il attend le coup humain)."""
    client.post("/start", json={"player1_type": "human", "player2_type": "ai_easy", "game": "quixo"})
    before = client.get("/board").json()
    body = client.post("/autoplay").json()
    assert body["status"] == "running"
    assert body["player_turn"] == 0          # toujours au tour de l'humain
    assert body["board"] == before           # plateau inchangé


def test_autoplay_runs_full_ai_game_to_completion(client):
    """Partie 100% IA : /autoplay déroule toute la partie et renvoie un gagnant."""
    client.post("/start", json={
        "player1_type": "ai_easy", "player2_type": "ai_easy",
        "player3_type": "ai_easy", "player4_type": "ai_easy", "game": "quixo",
    })
    body = client.post("/autoplay").json()
    assert body["status"] == "game_over"
    assert body["winner"] in ("X", "O")


# test de /ai_step

def test_ai_step_does_nothing_on_human_turn(client):
    """Au tour d'un humain, /ai_step ne joue rien (played=False)."""
    client.post("/start", json={"player1_type": "human", "player2_type": "ai_easy", "game": "quixo"})
    before = client.get("/board").json()
    body = client.post("/ai_step").json()
    assert body["played"] is False
    assert body["player_turn"] == 0
    assert body["board"] == before


def test_ai_step_plays_exactly_one_ai_move(client):
    """Partie 100% IA : /ai_step joue UN coup et renvoie ce coup + le plateau."""
    client.post("/start", json={
        "player1_type": "ai_easy", "player2_type": "ai_easy",
        "player3_type": "ai_easy", "player4_type": "ai_easy", "game": "quixo",
    })
    body = client.post("/ai_step").json()
    assert body["played"] is True
    assert body["seat"] == 0                       # le siège 0 a joué
    assert "move" in body and body["move"]["row_end"] is not None
    assert body["player_turn"] == 1                # au tour du siège suivant
    assert body["status"] == "running"


# test de /move play_ai flag

def test_move_play_ai_false_does_not_run_ai(client):
    """play_ai=false : /move applique seulement le coup humain, l'IA ne joue pas."""
    client.post("/start", json={"player1_type": "human", "player2_type": "ai_easy", "game": "quixo"})
    body = client.post("/move", json={
        "row_start": 2, "col_start": 0, "row_end": 2, "col_end": 4, "play_ai": False,
    }).json()
    assert body["valid"] is True
    # l'IA n'a pas joué -> plateau == plateau juste après le coup humain, et c'est son tour
    assert body["board"] == body["board_after_human"]
    assert body["player_turn"] == 1
    # ... et on peut faire jouer l'IA pas à pas ensuite
    step = client.post("/ai_step").json()
    assert step["played"] is True
    assert step["player_turn"] == 0


def test_move_play_ai_default_runs_ai(client):
    """Par défaut (play_ai absent), l'IA répond comme avant (rétro-compatible)."""
    client.post("/start", json={"player1_type": "human", "player2_type": "ai_easy", "game": "quixo"})
    body = client.post("/move", json={
        "row_start": 2, "col_start": 0, "row_end": 2, "col_end": 4,
    }).json()
    assert body["valid"] is True
    assert body["player_turn"] == 0  # l'IA a répondu, le tour revient à l'humain
