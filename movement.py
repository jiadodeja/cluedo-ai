# a move is like UP 2, RIGHT 2
# short forms work too like U 2, R 2  or  U2, R2
# parts are separated by commas and a part with no number means 1 step


class MoveError(Exception):
    # raised when a move breaks a rule
    # the message says what went wrong
    pass


class MoveResult:
    # what you get back from a move that is allowed
    def __init__(self, end_position, room_entered, steps_used):
        self.end_position = end_position  # last hallway square the player stood on
        self.room_entered = room_entered  # a Room if the move went through a door else None
        self.steps_used = steps_used


# the words the player can type
# each one is (row change, column change)
DIRECTION_WORDS = {
    "UP": (-1, 0),
    "U": (-1, 0),
    "DOWN": (1, 0),
    "D": (1, 0),
    "LEFT": (0, -1),
    "L": (0, -1),
    "RIGHT": (0, 1),
    "R": (0, 1),
}


class MovementRules:

    def __init__(self, board):
        self.board = board

    def parse(self, text):
        # turns text like "UP 2, RIGHT 2" into a list like [((-1, 0), 2), ((0, 1), 2)]
        # raises MoveError if the text can't be understood
        moves = []

        for part in text.upper().split(","):
            part = part.strip()

            # split the part into the letters and the number like "UP" and "2"
            letters = 0
            while letters < len(part) and part[letters].isalpha():
                letters += 1
            word = part[:letters]
            number = part[letters:].strip()

            if word not in DIRECTION_WORDS or (number != "" and not number.isdecimal()):
                raise MoveError(f'I did not understand "{part}". Type moves like: UP 2, RIGHT 2')

            # no number means one step
            if number == "":
                count = 1
            else:
                count = int(number)
            if count < 1:
                raise MoveError("The number of steps must be 1 or more.")

            moves.append((DIRECTION_WORDS[word], count))

        return moves

    def check_path(self, start, moves, steps_left, occupied, forbidden_room=None):
        # walks the moves one step at a time and checks every step
        # occupied is the set of squares where other characters stand
        # forbidden_room is the room the player left this turn (can't go back in)
        # A bad command does nothing except show an error, so the player never ends up half way
        # gives back a MoveResult or raises MoveError if a step is not allowed
        position = start
        steps_used = 0
        room_entered = None

        for direction, count in moves:
            for _ in range(count):
                if room_entered is not None:
                    raise MoveError(
                        "Your move ends when you enter a room. "
                        "Remove the steps after the door."
                    )
                if steps_used == steps_left:
                    raise MoveError(f"That is too many steps. You only have {steps_left} left.")

                row, col = position
                row_change, col_change = direction
                next_position = (row + row_change, col + col_change)

                if not self.board.is_on_board(next_position):
                    raise MoveError("That move goes off the board.")

                if self.board.is_hallway(next_position):
                    if next_position in occupied:
                        raise MoveError(
                            f"Another character is standing on {next_position}. "
                            "You cannot walk through them."
                        )
                    position = next_position
                else:
                    # not a hallway so the only way in is through a door
                    room = self.board.room_entered_by_step(position, next_position)
                    if room is None:
                        raise MoveError(f"You cannot walk through a wall at {next_position}.")
                    if room is forbidden_room:
                        raise MoveError(
                            f"You cannot go back into the {room.name} on the same turn "
                            "you left it."
                        )
                    room_entered = room

                steps_used += 1

        return MoveResult(position, room_entered, steps_used)
