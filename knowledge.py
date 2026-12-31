from constants import CHARACTER_NAMES, WEAPON_NAMES, ROOM_NAMES, ALL_CARD_NAMES


class KnowledgeBase:
    # the clue sheet of one AI player
    # it only uses what the AI has seen itself so it never looks at other players' cards

    def __init__(self, my_name, my_card_names, player_names):
        self.my_name = my_name
        self.player_names = player_names  # every player including eliminated ones

        # card name -> name of the player who has it
        self.holders = {}

        # player name -> set of card names that player does not have
        self.does_not_have = {}
        for name in player_names:
            self.does_not_have[name] = set()

        # each clue is a tuple of player name and a list of card names
        # it means that player has at least one of those cards
        # example: ("Mrs. White", ["Professor Plum", "Rope", "Hall"]) means Mrs. White has at least one of those 3
        self.clues = []

        # the cards that could still be in the envelope
        self.possible_characters = set(CHARACTER_NAMES)
        self.possible_weapons = set(WEAPON_NAMES)
        self.possible_rooms = set(ROOM_NAMES)

        # sentences about what the AI worked out, printed when thinking is on
        self.notes = []

        # the AI knows its own hand for sure
        for card_name in my_card_names:
            self.set_holder(card_name, my_name)

        # and it knows it does not have any of the other cards
        for card_name in ALL_CARD_NAMES:
            if card_name not in my_card_names:
                self.does_not_have[my_name].add(card_name)

    def possible_set_for(self, card_name):
        # gives back the possible list for this kind of card (character, weapon or room)
        # for example Rope gives back the possible weapons
        if card_name in CHARACTER_NAMES:
            return self.possible_characters
        if card_name in WEAPON_NAMES:
            return self.possible_weapons
        return self.possible_rooms

    def set_holder(self, card_name, player_name):
        # this player has the card so nobody else has it and it is not in the envelope
        if card_name in self.holders:
            return  # already known

        self.holders[card_name] = player_name
        self.possible_set_for(card_name).discard(card_name)
        for name in self.player_names:
            if name != player_name:
                self.does_not_have[name].add(card_name)

    def see_suggestion(self, card_names, passed_names, refuter_name, shown_card_name):
        # call this once for every suggestion in the game
        # card_names is the 3 suggested cards
        # passed_names is the players who had none of the 3 cards so they could not refute
        # the player who made the suggestion is never in passed_names
        # refuter_name is the player who showed a card or None if nobody did
        # shown_card_name is the card this AI was shown or None if this AI did not see it
        for name in passed_names:
            for card_name in card_names:
                self.does_not_have[name].add(card_name)

        if refuter_name is not None and refuter_name != self.my_name:
            if shown_card_name is not None:
                self.set_holder(shown_card_name, refuter_name)
            else:
                # the AI did not see the card so all it knows is that this player has one of the 3
                self.clues.append((refuter_name, list(card_names)))

        self.deduce()

    def deduce(self):
        # keeps going until use_clues and find_solution_cards both learn nothing new
        # they run in a loop because what one finds out can help the other
        learned = True
        while learned:
            learned = False
            if self.use_clues():
                learned = True
            if self.find_solution_cards():
                learned = True

    def could_hold(self, player_name, card_name):
        # false if this player can not have this card
        # that is when they are already crossed off for it or when the card is in the envelope
        if card_name in self.does_not_have[player_name]:
            return False
        if self.is_solution_card(card_name):
            return False
        return True

    def is_solution_card(self, card_name):
        # true when this is the only card left in its possible list
        # that means it must be in the envelope
        possible = self.possible_set_for(card_name)
        return len(possible) == 1 and card_name in possible

    def use_clues(self):
        # go through every clue and cross off the cards that player can not have
        # if only one card is left in a clue then the player must have it
        learned = False
        open_clues = []

        for player_name, card_names in self.clues:
            options = []
            already_known = False
            for card_name in card_names:
                if self.holders.get(card_name) == player_name:
                    already_known = True
                elif self.could_hold(player_name, card_name):
                    options.append(card_name)

            if already_known:
                continue  # the clue is already used up, the player is known to have one of the cards

            if len(options) == 1:
                must_have = options[0]
                self.set_holder(must_have, player_name)
                self.notes.append(
                    f"{player_name} must have {must_have}, because the other cards "
                    "in that clue are ruled out."
                )
                learned = True
            elif len(options) > 1:
                open_clues.append((player_name, options))

        self.clues = open_clues
        return learned

    def find_solution_cards(self):
        # a card that no player can have must be in the envelope
        learned = False
        for card_name in ALL_CARD_NAMES:
            possible = self.possible_set_for(card_name)

            # skip this card if a player has it because it is already crossed off
            # also skip it if it is the only card left in its list because that one is already known
            if card_name not in possible or len(possible) == 1:
                continue

            nobody_has_it = True
            for player_name in self.player_names:
                if card_name not in self.does_not_have[player_name]:
                    nobody_has_it = False

            if nobody_has_it:
                possible.clear()
                possible.add(card_name)
                self.notes.append(
                    f"{card_name} must be in the envelope, because no player can have it."
                )
                learned = True
        return learned

    def solution_is_known(self):
        # true when one character, one weapon and one room are left
        if len(self.possible_characters) != 1:
            return False
        if len(self.possible_weapons) != 1:
            return False
        if len(self.possible_rooms) != 1:
            return False
        return True

    def solution_names(self):
        # gives back (character, weapon, room)
        # only use this when solution_is_known is True
        character = list(self.possible_characters)[0]
        weapon = list(self.possible_weapons)[0]
        room = list(self.possible_rooms)[0]
        return character, weapon, room

    def get_new_notes(self):
        # gives back the notes since the last call and clears them
        notes = self.notes
        self.notes = []
        return notes

    def names_text(self, all_names, possible):
        # turns the names that are still in possible into one text like Rope, Dagger
        # they stay in the same order as all_names so it always looks the same
        names = []
        for name in all_names:
            if name in possible:
                names.append(name)
        return ", ".join(names)

    def clue_sheet_text(self):
        # the whole clue sheet as text that the game can print
        characters = self.names_text(CHARACTER_NAMES, self.possible_characters)
        weapons = self.names_text(WEAPON_NAMES, self.possible_weapons)
        rooms = self.names_text(ROOM_NAMES, self.possible_rooms)

        lines = []
        lines.append("Could be the murderer: " + characters)
        lines.append("Could be the weapon: " + weapons)
        lines.append("Could be the room: " + rooms)

        lines.append("Cards known to be held:")
        for card_name in ALL_CARD_NAMES:
            if card_name in self.holders:
                lines.append(f"  {card_name} is held by {self.holders[card_name]}")

        if self.clues:
            lines.append("Clues still open:")
            for player_name, card_names in self.clues:
                lines.append(f"  {player_name} has at least one of: " + ", ".join(card_names))

        return "\n".join(lines)
