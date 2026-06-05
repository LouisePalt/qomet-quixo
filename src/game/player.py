class Player:

    def __init__(self, player_color: str, player_type: str, nb_pawn: int | None = None):

        self.player_color = player_color
        self.player_type = player_type
        self.nb_pawn = nb_pawn
        # siège (index 0-3) attribué par GameState ; sert au Quixo 4 joueurs
        # à distinguer les deux coéquipiers de même couleur via le point.
        self.seat = None
        # siège du coéquipier (même couleur, autre siège) en Quixo 4 joueurs et None hors mode équipe. Permet à l'IA d'orienter le point vers lui.
        self.teammate_seat = None