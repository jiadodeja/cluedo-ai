class Suggestion:
    # one suggestion that was made in the game
    # it only stores names (text) not Card objects

    def __init__(self, turn_number, suggester_name, character, weapon, room):
        self.turn_number = turn_number
        self.suggester_name = suggester_name
        self.character = character
        self.weapon = weapon
        self.room = room

        # these are filled in while the game goes around the table looking for someone to refute
        self.passed_names = []       # players who had none of the 3 cards so they could not refute
        self.refuter_name = None     # the player who refuted or None if nobody did
        self.shown_card_name = None  # the card that was shown, only the suggester may see it

    def card_names(self):
        # the 3 suggested cards as a list
        return [self.character, self.weapon, self.room]

    def text(self, viewer_name):
        # one line that describes this suggestion
        # only the suggester gets to see which card was shown
        line = (
            f"Turn {self.turn_number}: {self.suggester_name} suggested "
            f"{self.character}, {self.weapon}, {self.room}."
        )

        if len(self.passed_names) > 0:
            line += " Passed: " + ", ".join(self.passed_names) + "."

        if self.refuter_name is None:
            line += " Nobody could refute it."
        else:
            line += f" Refuted by {self.refuter_name}"
            if viewer_name == self.suggester_name:
                line += f" (showed {self.shown_card_name})"
            line += "."

        return line


class SuggestionLog:
    # every suggestion so far

    def __init__(self):
        self.suggestions = []

    def add(self, suggestion):
        self.suggestions.append(suggestion)

    def history_text(self, viewer_name):
        # all the suggestions as text
        # viewer_name is who is reading the screen so it decides which shown cards they can see
        if len(self.suggestions) == 0:
            return "No suggestions have been made yet."

        lines = []
        for suggestion in self.suggestions:
            lines.append(suggestion.text(viewer_name))
        return "\n".join(lines)

    def shown_to_text(self, viewer_name):
        # the cards other players have shown this player so far
        lines = []
        for suggestion in self.suggestions:
            if suggestion.suggester_name == viewer_name and suggestion.shown_card_name is not None:
                lines.append(f"  {suggestion.shown_card_name} (shown by {suggestion.refuter_name})")

        if len(lines) == 0:
            return "You have not been shown any cards yet."
        return "Cards shown to you so far:\n" + "\n".join(lines)
