import random

from constants import CHARACTER_NAMES, WEAPON_NAMES
from knowledge import KnowledgeBase
from player import Player

# up, down, left and right as (row change, column change)
DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


class AIPlayer(Player):
    # a computer player
    # it keeps a clue sheet (a KnowledgeBase) and uses it to make every choice

    def __init__(self, character):
        super().__init__(character)
        self.is_ai = True
        self.knowledge = None  # made in setup_knowledge once the cards are dealt

        # card name -> list of players this AI has already shown that card to
        self.shown_to = {}

    def setup_knowledge(self, player_names):
        # call this after the cards are dealt
        # player_names is every player in the game
        card_names = []
        for card in self.hand:
            card_names.append(card.name)
        self.knowledge = KnowledgeBase(self.name, card_names, player_names)

    def wants_to_accuse(self):
        # only accuse when the clue sheet has just one character, one weapon and one room left
        return self.knowledge.solution_is_known()

    def make_accusation(self):
        # gives back (character, weapon, room)
        return self.knowledge.solution_names()


    def choose_suggestion(self):
        # gives back (character name, weapon name)
        # it asks about cards that could still be in the envelope
        character = self.pick_possible(CHARACTER_NAMES, self.knowledge.possible_characters)
        weapon = self.pick_possible(WEAPON_NAMES, self.knowledge.possible_weapons)
        return character, weapon

    def pick_possible(self, all_names, possible):
        # picks a random name that could still be in the envelope
        options = []
        for name in all_names:
            if name in possible:
                options.append(name)

        if len(options) == 0:
            # this should never happen
            # but random.choice crashes on an empty list so use every name instead
            options = list(all_names)
        return random.choice(options)


    def choose_card_to_show(self, matching_cards, suggester_name):
        # picks which card to show when the AI can refute a suggestion
        # if the AI already showed this player one of these cards before show that same one
        # because it tells them nothing new
        for card in matching_cards:
            if suggester_name in self.shown_to.get(card.name, []):
                return card

        card = random.choice(matching_cards)
        if card.name not in self.shown_to:
            self.shown_to[card.name] = []
        self.shown_to[card.name].append(suggester_name)
        return card

    # a turn that starts in a room
    def choose_room_action(self, actions, room):
        # actions is a list of "ROLL", "SECRET" and "STAY"
        # gives back the one the AI wants
        possible_rooms = self.knowledge.possible_rooms

        # stay and suggest if this room could be the murder room
        # else take the secret passage if it leads to a room that could be the murder room
        # else roll the die and leave
        if "STAY" in actions and room.name in possible_rooms:
            return "STAY"
        if "SECRET" in actions and room.secret_passage_to.name in possible_rooms:
            return "SECRET"
        if "ROLL" in actions:
            return "ROLL"
        return actions[0]

    def choose_moves(self, board, start, steps_left, occupied, forbidden_room):
        # gives back the steps the AI walks this turn
        # each step looks like ((row change, column change), 1) so ((0, 1), 1) is one step right
        # if the room is too far away the AI just walks as far as it can
        moves = self.plan_path(board, start, occupied, forbidden_room)
        return moves[:steps_left]

    def choose_door(self, board, doors, occupied, forbidden_room):
        # when leaving a room picks the door with the shortest way to a room the AI wants
        best_door = doors[0]
        best_length = None
        for door in doors:
            moves = self.plan_path(board, door.outside, occupied, forbidden_room)
            if len(moves) > 0 and (best_length is None or len(moves) < best_length):
                best_door = door
                best_length = len(moves)
        return best_door

    def plan_path(self, board, start, occupied, forbidden_room):
        # gives back the whole way to the nearest wanted room as a list of steps
        # gives back an empty list if no room can be reached at all
        wanted = self.wanted_rooms(board, forbidden_room)
        moves = self.search(board, start, occupied, wanted)

        if len(moves) == 0:
            # no wanted room can be reached so go to any other room
            others = []
            for room in board.rooms():
                if room is not forbidden_room:
                    others.append(room)
            moves = self.search(board, start, occupied, others)
        return moves

    def wanted_rooms(self, board, forbidden_room):
        # the rooms the AI wants to visit are the ones that could still be the murder room
        # when only one is left the AI keeps going back to it
        # a suggestion there always teaches it something, because nobody holds that room card
        possible_rooms = self.knowledge.possible_rooms
        rooms = []
        for room in board.rooms():
            if room is forbidden_room:
                continue
            if room.name in possible_rooms:
                rooms.append(room)
        return rooms

    def search(self, board, start, occupied, rooms):
        # breadth first search over the hallway squares
        # it checks every square 1 step away, then every square 2 steps away and so on
        # so the first door it reaches is the closest one
        # it looks for the square right outside a door of one of these rooms
        # gives back the steps with the step through the door last
        # gives back an empty list if no door can be reached
        goals = {}  # square in front of a door -> that Door
        for room in rooms:
            for door in room.doors:
                goals[door.outside] = door

        came_from = {start: None}  # square -> the square we came from
        queue = [start]
        while len(queue) > 0:
            square = queue.pop(0)
            if square in goals:
                return self.make_moves(came_from, square, goals[square])

            for row_change, col_change in DIRECTIONS:
                next_square = (square[0] + row_change, square[1] + col_change)
                if next_square in came_from:
                    continue
                if not board.is_hallway(next_square) or next_square in occupied:
                    continue
                came_from[next_square] = square
                queue.append(next_square)

        return []

    def make_moves(self, came_from, end_square, door):
        # came_from remembers which square each square was reached from
        # so walk backwards from the end square to the start
        # then turn each pair of squares next to each other into one move
        squares = []
        square = end_square
        while square is not None:
            squares.append(square)
            square = came_from[square]
        squares.reverse()

        # the last step goes through the door
        squares.append(door.inside)

        moves = []
        for i in range(1, len(squares)):
            row_change = squares[i][0] - squares[i - 1][0]
            col_change = squares[i][1] - squares[i - 1][1]
            moves.append(((row_change, col_change), 1))
        return moves
