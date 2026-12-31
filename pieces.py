class Token:
    # a piece is either on a hallway square (position is set, room is None)
    # or inside a room (room is set, position is None)

    def __init__(self, name):
        self.name = name
        self.position = None  # (row, col) when on a hallway square
        self.room = None      # a Room when inside a room

    def place_on_square(self, position):
        self.position = position
        self.room = None

    def place_in_room(self, room):
        self.room = room
        self.position = None

    def is_in_room(self):
        return self.room is not None

    def location_text(self):
        # where the piece is as text for the screen
        if self.room is not None:
            return "in the " + self.room.name
        return "in the hallway at " + str(self.position)


class CharacterToken(Token):

    def __init__(self, name, symbol, start_position):
        super().__init__(name)
        self.symbol = symbol  # two letters drawn on the map
        self.place_on_square(start_position)


class WeaponToken(Token):
    # weapons are always inside a room

    def __init__(self, name, start_room):
        super().__init__(name)
        self.place_in_room(start_room)
