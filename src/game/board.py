class Board:
    """
    Représente le plateau du jeu
    """

    def __init__(self, size: int, valid_cells: set[tuple[int, int]], empty: str = ".", initial_value = None):
        """
        Initialise le plateau de jeu avec une grille vide
        """
        self.size = size
        self.valid_cells = valid_cells
        self.empty = empty
        self.initial_value = initial_value
        self.grid = [
            [
                (self.initial_value if self.initial_value is not None else self.empty)
                for col in range(size)
            ]
            for row in range(size)
        ]
        # Grille parallèle des "points" d'orientation (Quixo 4 joueurs) :
        # pour chaque case, le siège (index joueur) vers qui le point pointe, ou None.
        self.dots = [[None for _ in range(size)] for _ in range(size)]

    def get_dot(self, row: int, col: int):
        """Renvoie le siège vers qui le point du cube est orienté, ou None."""
        return self.dots[row][col]

    def set_dot(self, row: int, col: int, seat):
        """Oriente le point du cube vers un siège, ou None pour aucun point."""
        self.dots[row][col] = seat

    def is_inside(self, row: int, col: int) -> bool:
        """Vérifie si les coordonnées sont dans la grille 5*5"""
        return 0 <= row < self.size and 0 <= col < self.size

    def is_valid_cell(self, row: int, col: int) -> bool:
        """Vérifie si la case est jouable (appartient à valid_cells)"""
        return (row, col) in self.valid_cells

    def get_cell(self, row: int, col: int) -> str:
        """
        Renvoie le contenu (valeur) d'une cellule
        """
        if not self.is_inside(row, col):
            raise ValueError("Coordinates outside the board")
        return self.grid[row][col]

    def set_cell(self, row: int, col: int, value: str):
        """
        Remplie une cellule avec valeur
        """
        if not self.is_inside(row, col):
            raise ValueError("Coordinates outside the board")
        self.grid[row][col] = value

    def is_empty(self, row: int, col: int) -> bool:
        """
        Vérifie si une cellule est vide
        """
        return self.get_cell(row, col) == self.empty

    def clear_cell(self, row: int, col: int):
        """
        Vide une cellule du plateau
        """
        self.set_cell(row, col, self.empty)

    def reset(self):
        """
        Remet le plateau à son état initial (vide)
        """
        for row in range(self.size):
            for col in range(self.size):
                if self.initial_value is not None:
                    self.grid[row][col] = self.initial_value
                else:
                    self.grid[row][col] = self.empty
                self.dots[row][col] = None

    def display(self):
        """
        Affiche le plateau de jeu
        """
        print("  " + " ".join(str(i) for i in range(self.size)))
        for i, row in enumerate(self.grid):
            print(f"{i} " + " ".join(row))

    def position_signature(self) -> tuple[str, ...]:
        """Signature de la position (pions sur le plateau uniquement)"""
        return tuple(
            self.grid[row][col]
            for row, col in sorted(self.valid_cells)
        )

    #fonction de copie du plateau pour l'ia
    def copy(self):
        """
        Fonction qui sert à copier le plateau
        """
        new_board = Board(self.size, self.valid_cells, self.empty, self.initial_value)
        for row in range(self.size):
            for col in range(self.size):
                new_board.grid[row][col] = self.grid[row][col]
                new_board.dots[row][col] = self.dots[row][col]
        return new_board
