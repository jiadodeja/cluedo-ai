from constants import (
    BOARD,
    HALLWAY_SYMBOL,
    ROOM_LETTERS,
    ROOM_DOORS,
    SECRET_PASSAGES,
)

# a square on the board is a tuple (row, col)
# row 0 is the top and col 0 is the left


class Door:
    def __init__(self, inside, outside):
        self.inside = inside    # the door square that is part of the room
        self.outside = outside  # the hallway square in front of the door


class Room:
    def __init__(self, name):
        self.name = name
        self.doors = []                # list of Door objects
        self.secret_passage_to = None  # another Room or None

    def has_secret_passage(self):
        return self.secret_passage_to is not None


class Board:
    def __init__(self):
        self.height = len(BOARD)
        self.width = len(BOARD[0])

        # make a Room for every room name
        self.rooms_by_name = {}
        for name in ROOM_LETTERS.values():
            self.rooms_by_name[name] = Room(name)

        # add the doors to their rooms
        # door_squares remembers which door square belongs to which room
        self.door_squares = {}
        for room_name, door_list in ROOM_DOORS.items():
            room = self.rooms_by_name[room_name]
            for inside, outside in door_list:
                door = Door(inside, outside)
                room.doors.append(door)
                self.door_squares[inside] = (room, door)

        # connect the secret passages
        for from_name, to_name in SECRET_PASSAGES.items():
            self.rooms_by_name[from_name].secret_passage_to = self.rooms_by_name[to_name]

    def rooms(self):
        return list(self.rooms_by_name.values())

    def is_on_board(self, position):
        row, col = position
        return 0 <= row < self.height and 0 <= col < self.width

    def is_hallway(self, position):
        if not self.is_on_board(position):
            return False
        row, col = position
        return BOARD[row][col] == HALLWAY_SYMBOL

    def room_entered_by_step(self, from_position, to_position):
        # a step only goes into a room if it lands on a door square
        # and starts from the hallway square in front of that door
        # gives back the Room or None if the step hits a wall
        if to_position not in self.door_squares:
            return None
        room, door = self.door_squares[to_position]
        if door.outside == from_position:
            return room
        return None

    def render(self, character_tokens):
        # draws the map as text
        # characters in a hallway are drawn on their square
        # characters in a room are not drawn, the game lists them instead
        symbols_on_squares = {}
        for token in character_tokens:
            if token.position is not None:
                symbols_on_squares[token.position] = token.symbol

        lines = []

        # column numbers on top
        header = "    " + " ".join([f"{col:2d}" for col in range(self.width)])
        lines.append(header)

        for row in range(self.height):
            cells = []
            for col in range(self.width):
                position = (row, col)
                symbol = BOARD[row][col]

                if position in symbols_on_squares:
                    cells.append(symbols_on_squares[position])
                elif position in self.door_squares:
                    cells.append("[]")
                elif symbol == HALLWAY_SYMBOL:
                    cells.append(" .")
                elif symbol in ROOM_LETTERS:
                    cells.append(" " + symbol)
                else:
                    cells.append("  ")  # blocked square
            lines.append(f"{row:2d}  " + " ".join(cells))

        return "\n".join(lines)

    def legend(self):
        parts = []
        for letter, name in ROOM_LETTERS.items():
            parts.append(f"{letter} = {name}")
        return (
            "Rooms: " + ", ".join(parts) + "\n"
            "Other: . = hallway, [] = door, two letters (like Sc) = a character\n"
            "Squares are written as (row, column)."
        )
