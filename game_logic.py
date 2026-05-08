class GameLogic:
    """
    Controls the rules of the Find the Differences game.
    It checks correct clicks, counts mistakes, tracks remaining differences,
    and decides when the game is completed or locked.
    """

    def __init__(self, max_mistakes=3):
        self.max_mistakes = max_mistakes
        self.mistakes = 0
        self.remaining = 0
        self.differences = []
        self.game_locked = True

    def start_new_game(self, differences):
        self.differences = differences
        self.mistakes = 0
        self.remaining = len(differences)
        self.game_locked = False

    def check_click(self, click_x, click_y):
        """
        Checks whether the player clicked inside an unfound difference region.
        Returns:
        - "correct" and the difference object if correct
        - "wrong" and None if wrong
        - "locked" and None if the game is locked
        - "completed" and None if all differences are already found
        """

        if self.game_locked:
            return "locked", None

        if self.remaining == 0:
            return "completed", None

        for difference in self.differences:
            if not difference.found and difference.contains_point(click_x, click_y):
                difference.found = True
                self.remaining -= 1

                if self.remaining == 0:
                    self.game_locked = True
                    return "completed", difference

                return "correct", difference

        self.mistakes += 1

        if self.mistakes >= self.max_mistakes:
            self.game_locked = True
            return "locked", None

        return "wrong", None

    def reveal_all(self):
        """
        Reveals all unfound differences and locks the game.
        Returns the list of differences that were not found.
        """

        unfound_differences = []

        for difference in self.differences:
            if not difference.found:
                difference.found = True
                unfound_differences.append(difference)

        self.remaining = 0
        self.game_locked = True

        return unfound_differences

    def get_status_text(self):
        return f"Remaining: {self.remaining}    Mistakes: {self.mistakes} / {self.max_mistakes}"