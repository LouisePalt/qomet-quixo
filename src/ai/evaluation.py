from src.game.board import Board
from src.game.game_state import GameState
from src.game.qomet_rules import QometRules

WIN_SCORE = 10000

# L'IA est spécifique à Qomet : on ancre les calculs sur les cases jouables Qomet.
VALID_CELLS = QometRules.VALID_CELLS


def _compute_all_squares() -> list[tuple[tuple[int, int], ...]]:
    squares = []
    for size in range(1, 7):
        for (row, col) in VALID_CELLS:
            corners = (
                (row, col),
                (row + size, col),
                (row, col + size),
                (row + size, col + size),
            )
            if all(c in VALID_CELLS for c in corners):
                squares.append(corners)
    return squares


#calculé une seule fois au démarrage pour éviter de recalculer les carrés à chaque fois que la fonction evaluate() est appelée
ALL_SQUARES = _compute_all_squares()


def _compute_cell_impact() -> dict[tuple[int, int], int]:
    impact = {cell: 0 for cell in VALID_CELLS}
    for square in ALL_SQUARES:
        for cell in square:
            impact[cell] += 1
    return impact


CELL_IMPACT = _compute_cell_impact()

def adjust_win_score(raw_score: int, ply_from_root: int) -> int:
    """préférer les victoires rapides et les défaites lentes à une profondeur de recherche limitée
    raw_score: score brut
    ply_from_root: nombre de demi coups depuis la racine (Joueur X jour = 1 demi coup, Joueur O jour = 1 demi coup, les deux ensembles = coup complet)
    """
    #victoire immédiate : on retourne le score maximal
    if raw_score >= WIN_SCORE:
        return WIN_SCORE - ply_from_root
    #défaite immédiate : on retourne le score minimal
    if raw_score <= -WIN_SCORE:
        return -WIN_SCORE + ply_from_root
    #on retourne le score tel quel
    return raw_score


def _count_potentiel_squares(board: Board, player_color: str) -> int:
    score = 0
    for square in ALL_SQUARES:
        mine, adv = 0, 0
        for (r, c) in square:
            cell = board.get_cell(r, c)
            if cell == player_color:
                mine += 1
            elif cell != QometRules.EMPTY:
                adv += 1
        if adv == 0 and mine > 0:
            score += mine
            if mine == 3:
                score += 5
            if mine == 4:
                score += 100
    return score


def _is_critical_danger(board: Board, adv_color: str) -> bool:
    for square in ALL_SQUARES:
        adv, blocked = 0, 0
        for (r, c) in square:
            cell = board.get_cell(r, c)
            if cell == adv_color:
                adv += 1
            elif cell != QometRules.EMPTY:
                blocked += 1
        if adv == 3 and blocked == 0:
            return True
    return False


def evaluate_mid_style(game_state: GameState, my_color: str) -> int:
    """Heuristique de position pour HardAI (QometEvaluator), sans tenir compte d'un coup précis
    Même base que MidAI.evaluate_move (_count_potentiel_squares, danger x3) mais sans :
    - bonus STRATEGIC_CELLS (placements en début de partie, voir MidAI)
    - bonus saut / éjection (flags sur Move, pertinents seulement au 1-ply MidAI)
    """
    board = game_state.board

    my_score = 0
    adv_score = 0
    critical_danger = False

    for square in ALL_SQUARES:
        my_count = 0
        adv_count = 0

        for (r, c) in square:
            cell = board.get_cell(r, c)
            if cell == my_color:
                my_count += 1
            elif cell != QometRules.EMPTY:
                adv_count += 1

        if my_count == 4 and adv_count == 0:
            return WIN_SCORE
        if adv_count == 4 and my_count == 0:
            return -WIN_SCORE

        if adv_count == 0 and my_count > 0:
            my_score += my_count
            if my_count == 3:
                my_score += 5

        if my_count == 0 and adv_count > 0:
            adv_score += adv_count
            if adv_count == 3:
                adv_score += 5

        if adv_count == 3 and my_count == 0:
            critical_danger = True

    if critical_danger:
        return my_score - adv_score * 3
    return my_score - adv_score