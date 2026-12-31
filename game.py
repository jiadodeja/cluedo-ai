import random

from ai_player import AIPlayer
from board import Board
from cards import Deck
from constants import (
    CHARACTER_NAMES,
    CHARACTER_SYMBOLS,
    WEAPON_NAMES,
    ROOM_NAMES,
    START_POSITIONS,
    MIN_PLAYERS,
    MAX_PLAYERS,
    DICE_SIDES,
)
from movement import MovementRules, MoveError
from pieces import CharacterToken, WeaponToken
from player import Player
from suggestion_log import Suggestion, SuggestionLog


class QuitGame(Exception):
    # raised when the player types QUIT or the input ends
    pass


class Game:

    def __init__(self):
        self.board = Board()
        self.movement = MovementRules(self.board)

        self.characters = {}   # character name -> CharacterToken including unplayed ones 
        self.weapons = {}      # weapon name -> WeaponToken
        self.players = []      # the Player objects in turn order
        self.solution = None   # the hidden Solution
        self.turn_number = 0
        self.winner = None     # the Player who won, None while the game goes on

        self.log = SuggestionLog()     # every suggestion made so far
        self.viewer_name = None        # the human at the keyboard right now, HISTORY uses it
        self.show_ai_thinking = False  # True when the computer players explain what they work out


    def setup(self, chosen_character_names, computer_names):
        # put the pieces on the board, hide the solution, make the players and deal the rest
        # computer_names are the characters that the computer plays
        self.create_character_tokens()
        self.create_weapon_tokens()

        deck = Deck()
        self.solution = deck.draw_solution()

        self.create_players(chosen_character_names, computer_names)
        hands = deck.deal(len(self.players))
        for player, hand in zip(self.players, hands):
            player.receive_cards(hand)

        # the computer players start their clue sheets once they have their cards
        player_names = []
        for player in self.players:
            player_names.append(player.name)
        for player in self.players:
            if player.is_ai:
                player.setup_knowledge(player_names)

    def create_character_tokens(self):
        # all 6 characters are on the board even if nobody plays them
        # they can still be named in a suggestion
        for name in CHARACTER_NAMES:
            start = START_POSITIONS[name]
            self.characters[name] = CharacterToken(name, CHARACTER_SYMBOLS[name], start)

    def create_weapon_tokens(self):
        # each weapon starts in a different random room
        rooms = random.sample(self.board.rooms(), len(WEAPON_NAMES))
        for name, room in zip(WEAPON_NAMES, rooms):
            self.weapons[name] = WeaponToken(name, room)

    def create_players(self, chosen_character_names, computer_names):
        # players take turns in the standard order
        # Miss Scarlett first
        # no matter which order they were picked in
        for name in CHARACTER_NAMES:
            if name in chosen_character_names:
                if name in computer_names:
                    self.players.append(AIPlayer(self.characters[name]))
                else:
                    self.players.append(Player(self.characters[name]))

    def ask_for_players(self):
        self.print_title("Welcome to Cluedo")
        print("Type QUIT at any prompt to stop the game.")
        print("Type HISTORY at any prompt to see the suggestions made so far.")

        count = self.ask_number(
            f"How many players? ({MIN_PLAYERS} to {MAX_PLAYERS}): ",
            MIN_PLAYERS,
            MAX_PLAYERS,
        )

        available = list(CHARACTER_NAMES)
        chosen = []
        computers = []
        for number in range(1, count + 1):
            index = self.ask_choice(f"Player {number}, choose your character:", available)
            name = available.pop(index)
            chosen.append(name)

            kind = self.ask_choice(f"Who plays {name}?", ["A human", "The computer"])
            if kind == 1:
                computers.append(name)

        return chosen, computers

    def ask_about_thinking(self, computers):
        # the computer players can print what they work out
        # it also shows their cards so it is only good for demos and testing
        if len(computers) == 0:
            return
        index = self.ask_choice(
            "Show what the computer players are thinking? This shows their cards.",
            ["No", "Yes"],
        )
        self.show_ai_thinking = (index == 1)


    def run(self):
        # plays turns until someone wins or someone types QUIT
        try:
            chosen, computers = self.ask_for_players()
            self.ask_about_thinking(computers)
            self.setup(chosen, computers)
            self.show_setup_summary()

            current = 0
            while self.winner is None:
                player = self.players[current]
                # a player who made a wrong accusation does not get a turn
                if player.is_active:
                    self.play_turn(player)
                # next player after the last one go back to the first
                current = (current + 1) % len(self.players)

            self.show_game_over()
        except QuitGame:
            print()
            print("Game stopped. Thanks for playing!")

    def show_setup_summary(self):
        self.print_title("Game setup")
        print("The murder solution has been picked and hidden.")
        print("The other 18 cards have been shuffled and dealt.")
        print()
        print("Turn order:")
        for player in self.players:
            if player.is_ai:
                kind = "computer"
            else:
                kind = "human"
            print(
                f"  {player.name} ({player.character.symbol}, {kind}) "
                f"starts at {player.character.position} with {len(player.hand)} cards"
            )


    def play_turn(self, player):
        self.turn_number += 1

        if player.is_ai:
            self.viewer_name = None
        else:
            self.pass_keyboard(player)
            self.viewer_name = player.name
        self.show_turn_start(player)

        # the player may accuse before doing anything else
        # an accusation uses up the whole turn so the rest is skipped if one was made
        if not self.offer_accusation(player):
            if player.character.is_in_room():
                self.turn_starting_in_room(player)
            else:
                self.turn_starting_in_hallway(player)

        # the chance to stay and suggest after being pulled into a room only lasts one turn
        player.was_moved_by_suggestion = False

        self.end_turn(player)

    def show_turn_start(self, player):
        self.print_title(f"Turn {self.turn_number}: {player.name} ({player.character.symbol})")

        if player.is_ai:
            # a computer's turn does not print the map or its cards
            # the clue sheet is only printed if the players turned thinking on
            print(f"{player.name} is a computer player and is {player.character.location_text()}.")
            if self.show_ai_thinking:
                print()
                print(player.knowledge.clue_sheet_text())
            print()
            return

        self.show_board()
        print()
        print(f"{player.name}, you are {player.character.location_text()}.")
        print("Your cards: " + player.hand_text())
        print("Type HISTORY at any time to see the suggestions so far.")
        print()

    def show_map(self):
        # prints just the map
        print(self.board.render(list(self.characters.values())))

    def show_board(self):
        # prints the map, the legend and what is inside each room
        self.show_map()
        print()
        print(self.board.legend())
        print()
        print("Inside the rooms:")
        for room in self.board.rooms():
            names = []
            for token in self.characters.values():
                if token.room is room:
                    names.append(token.name)
            for token in self.weapons.values():
                if token.room is room:
                    names.append(token.name)

            if names:
                contents = ", ".join(names)
            else:
                contents = "empty"

            passage = ""
            if room.has_secret_passage():
                passage = f"  (secret passage to the {room.secret_passage_to.name})"
            print(f"  {room.name}: {contents}{passage}")

    # a turn that starts in a hallway

    def turn_starting_in_hallway(self, player):
        if not player.is_ai:
            self.ask(f"{player.name}, press Enter to roll the die: ")
        roll = random.randint(1, DICE_SIDES)
        print(f"{player.name} rolled a {roll}.")
        self.walk(player, roll, forbidden_room=None)

    # a turn that starts inside a room

    def turn_starting_in_room(self, player):
        room = player.character.room
        open_doors = self.get_open_doors(room, player)

        # build the list of things the player is allowed to do
        # texts are what the player reads
        # actions are code words the program checks below
    
        texts = []
        actions = []
        if open_doors:
            texts.append("Roll the die and leave the room")
            actions.append("ROLL")
        if room.has_secret_passage():
            texts.append(
                f"Take the secret passage to the {room.secret_passage_to.name} (no roll needed)"
            )
            actions.append("SECRET")
        if player.was_moved_by_suggestion:
            texts.append("Stay here and make a suggestion")
            actions.append("STAY")

        if len(actions) == 0:
            print(f"Every door is blocked by another character. {player.name} cannot move this turn.")
            return

        if player.is_ai:
            action = player.choose_room_action(actions, room)
            print(f"{player.name} chooses: {texts[actions.index(action)]}.")
        else:
            index = self.ask_choice("What do you want to do?", texts)
            action = actions[index]

        if action == "SECRET":
            destination = room.secret_passage_to
            player.character.place_in_room(destination)
            print(f"{player.name} takes the secret passage from the {room.name} to the {destination.name}.")
            self.make_suggestion(player, destination)

        elif action == "STAY":
            self.make_suggestion(player, room)

        else:  # ROLL
            roll = random.randint(1, DICE_SIDES)
            print(f"{player.name} rolled a {roll}.")
            door = self.choose_exit_door(player, open_doors)

            # stepping out of the door is the first step of the move
            player.character.place_on_square(door.outside)
            print(f"{player.name} steps out of the {room.name} to {door.outside}.")
            self.walk(player, roll - 1, forbidden_room=room)

    def get_open_doors(self, room, player):
        # the doors of a room that are not blocked by another character
        occupied = self.occupied_squares(player)
        open_doors = []
        for door in room.doors:
            if door.outside not in occupied:
                open_doors.append(door)
        return open_doors

    def choose_exit_door(self, player, doors):
        # one door means use it 
        # more than one means ask the player or let the computer pick
        if len(doors) == 1:
            return doors[0]
        if player.is_ai:
            return player.choose_door(
                self.board,
                doors,
                self.occupied_squares(player),
                player.character.room,
            )
        options = []
        for door in doors:
            options.append(f"Door that opens to {door.outside}")
        index = self.ask_choice("Which door do you want to use?", options)
        return doors[index]

    # walking around the board

    def occupied_squares(self, moving_player):
        # the hallway squares where the other characters stand
        occupied = set()
        for token in self.characters.values():
            if token is not moving_player.character and token.position is not None:
                occupied.add(token.position)
        return occupied

    def walk(self, player, steps_left, forbidden_room):
        # the player walks until the steps run out, they enter a room or they type DONE
        token = player.character

        if player.is_ai:
            self.ai_walk(player, steps_left, forbidden_room)
            return

        # show the map right before the first move so it has not scrolled off the screen
        if steps_left > 0:
            self.show_map()
            print()

        while steps_left > 0:
            text = self.ask(
                f"{player.name}, you are at {token.position} with {steps_left} step(s) left. "
                "Enter your move (e.g. UP 2, RIGHT 2), MAP, ACCUSE, or DONE: "
            )
            command = text.upper()

            if command == "DONE":
                break
            if command == "MAP":
                self.show_board()
                continue
            if command == "ACCUSE":
                names = self.ask_for_accusation()
                if names is not None:
                    character_name, weapon_name, room_name = names
                    self.resolve_accusation(player, character_name, weapon_name, room_name)
                    return
                continue

            try:
                moves = self.movement.parse(text)
                result = self.movement.check_path(
                    token.position,
                    moves,
                    steps_left,
                    self.occupied_squares(player),
                    forbidden_room,
                )
            except MoveError as error:
                # the move was not allowed so explain why and ask again
                print(f"Invalid move: {error}")
                continue

            steps_left -= result.steps_used

            if self.apply_move(player, result):
                # entering a room ends the move even if steps are left
                self.make_suggestion(player, result.room_entered)
                return

        print(f"{player.name} ends the turn {token.location_text()}.")

    def apply_move(self, player, result):
        # puts the character where the move ended
        # gives back True if the move went into a room
        token = player.character
        if result.room_entered is not None:
            token.place_in_room(result.room_entered)
            print(f"{player.name} enters the {result.room_entered.name}.")
            return True

        token.place_on_square(result.end_position)
        print(f"{player.name} moves to {token.position}.")
        return False

    def ai_walk(self, player, steps_left, forbidden_room):
        # the computer picks all its steps at once instead of typing them
        # then check_path checks them with the same rules as a human's move
        token = player.character
        occupied = self.occupied_squares(player)
        moves = player.choose_moves(self.board, token.position, steps_left, occupied, forbidden_room)

        result = None
        if len(moves) > 0:
            try:
                result = self.movement.check_path(
                    token.position, moves, steps_left, occupied, forbidden_room
                )
            except MoveError as error:
                # this should never happen
                # it would mean a bug in the computer's path
                print(f"The computer made an invalid move: {error}")

        if result is not None and self.apply_move(player, result):
            self.make_suggestion(player, result.room_entered)
            return

        print(f"{player.name} ends the turn {token.location_text()}.")

    def make_suggestion(self, player, room):
        # the room is always the room the player is in
        # the suggested character and weapon get moved into that room
        # then the other players try to refute it
        print()
        if player.is_ai:
            print(f"{player.name} is in the {room.name} and makes a suggestion.")
            character_name, weapon_name = player.choose_suggestion()
        else:
            print(f"{player.name}, you are in the {room.name}. You must make a suggestion.")
            character_index = self.ask_choice("Which character do you suggest?", CHARACTER_NAMES)
            weapon_index = self.ask_choice("Which weapon do you suggest?", WEAPON_NAMES)
            character_name = CHARACTER_NAMES[character_index]
            weapon_name = WEAPON_NAMES[weapon_index]

        print()
        print(f"{player.name} suggests it was {character_name}, with the {weapon_name}, in the {room.name}.")
        self.move_suggested_pieces(player, character_name, weapon_name, room)
        self.check_refutation(player, character_name, weapon_name, room)

        # the player may accuse straight away, for example after learning the last card
        self.offer_accusation(player)

    def move_suggested_pieces(self, player, character_name, weapon_name, room):
        character = self.characters[character_name]
        weapon = self.weapons[weapon_name]

        if character.room is not room:
            character.place_in_room(room)
            print(f"{character.name} is moved into the {room.name}.")

            # if another player controls this character, remember they were pulled here
            # on their next turn they may stay and make a suggestion
            owner = self.player_of(character)
            if owner is not None and owner != player:
                owner.was_moved_by_suggestion = True

        if weapon.room is not room:
            weapon.place_in_room(room)
            print(f"The {weapon.name} is moved into the {room.name}.")

    def check_refutation(self, suggester, character_name, weapon_name, room):
        # go around the table in turn order starting with the player after the suggester
        # the first player who has one of the 3 suggested cards must show one of them
        suggestion = Suggestion(self.turn_number, suggester.name, character_name, weapon_name, room.name)
        card_names = suggestion.card_names()

        print()
        start = self.players.index(suggester)
        for step in range(1, len(self.players)):
            # the % goes back to the first player after the last one
            other = self.players[(start + step) % len(self.players)]
            matching = other.matching_cards(card_names)

            if len(matching) == 0:
                suggestion.passed_names.append(other.name)
                print(f"{other.name} cannot refute the suggestion.")
                continue

            print(f"{other.name} can refute the suggestion and shows a card to {suggester.name}.")
            card = self.choose_card_to_show(other, matching, suggestion)
            suggestion.refuter_name = other.name
            suggestion.shown_card_name = card.name
            self.show_card_privately(suggester, other, card)
            break

        if suggestion.refuter_name is None:
            print("Nobody could refute the suggestion.")

        self.log.add(suggestion)
        self.tell_ai_players(suggestion)

    def choose_card_to_show(self, refuter, matching_cards, suggestion):
        # a computer picks by itself
        # a human picks in private
        if refuter.is_ai:
            return refuter.choose_card_to_show(matching_cards, suggestion.suggester_name)

        # remember who was looking so they can be put back after the refuter picks
        old_viewer = self.viewer_name
        self.pass_keyboard(refuter)
        self.viewer_name = refuter.name

        print(
            f"{suggestion.suggester_name} suggested {suggestion.character}, "
            f"{suggestion.weapon}, {suggestion.room}."
        )
        if len(matching_cards) == 1:
            card = matching_cards[0]
            print(f"{refuter.name}, you only have one of those cards, so you must show the {card.name}.")
            self.ask("Press Enter to show it: ")
        else:
            options = []
            for card in matching_cards:
                options.append(card.name)
            index = self.ask_choice(f"{refuter.name}, which card do you want to show?", options)
            card = matching_cards[index]

        self.viewer_name = old_viewer
        return card

    def show_card_privately(self, suggester, refuter, card):
        # only the player who made the suggestion sees which card was shown
        if suggester.is_ai:
            if not refuter.is_ai:
                # the human refuter's cards are still on the screen so hide them
                self.hide_screen()
            return

        if not refuter.is_ai:
            # if the refuter is a human, they have the keyboard and can see their own cards
            # the suggester is a human, so they need to see the card in private 
            # the keyboard is with the refuter so give it back
            self.pass_keyboard(suggester)
            self.viewer_name = suggester.name
        print(f"{refuter.name} shows you: {card.name} ({card.card_type})")

    def tell_ai_players(self, suggestion):
        # every computer player updates its clue sheet with what it was able to see
        for player in self.players:
            if not player.is_ai:
                continue

            # only the computer that made the suggestion was shown the card
            shown_card_name = None
            if player.name == suggestion.suggester_name:
                shown_card_name = suggestion.shown_card_name

            player.knowledge.see_suggestion(
                suggestion.card_names(),
                suggestion.passed_names,
                suggestion.refuter_name,
                shown_card_name,
            )
            self.show_ai_notes(player)

    def show_ai_notes(self, player):
        # prints what the computer just worked out if the players asked to see it
        notes = player.knowledge.get_new_notes()
        if self.show_ai_thinking:
            for note in notes:
                print(f"  [{player.name} thinks] {note}")

    def offer_accusation(self, player):
        # this is called at the start of a turn and again right after a suggestion
        # an accusation does not need a room so the player can be on any square
        # gives back True if the player made an accusation because that uses up their turn
        if player.is_ai:
            if not player.wants_to_accuse():
                return False
            print(f"{player.name} has worked out the answer and makes an accusation.")
            names = player.make_accusation()
        else:
            index = self.ask_choice(
                "Do you want to make an accusation? A wrong one puts you out of the game.",
                ["No", "Yes"],
            )
            if index == 0:
                return False
            names = self.ask_for_accusation()
            if names is None:
                return False

        character_name, weapon_name, room_name = names
        self.resolve_accusation(player, character_name, weapon_name, room_name)
        return True

    def ask_for_accusation(self):
        # asks for the 3 cards
        # gives back (character, weapon, room) or None if the player changes their mind
        character_index = self.ask_choice("Which character do you accuse?", CHARACTER_NAMES)
        weapon_index = self.ask_choice("Which weapon?", WEAPON_NAMES)
        room_index = self.ask_choice("Which room?", ROOM_NAMES)

        character_name = CHARACTER_NAMES[character_index]
        weapon_name = WEAPON_NAMES[weapon_index]
        room_name = ROOM_NAMES[room_index]

        print(f"You are about to accuse {character_name}, with the {weapon_name}, in the {room_name}.")
        index = self.ask_choice("Are you sure?", ["Yes, make the accusation", "No, go back"])
        if index == 1:
            return None
        return character_name, weapon_name, room_name

    def resolve_accusation(self, player, character_name, weapon_name, room_name):
        # a correct accusation wins the game and a wrong one puts the player out
        print()
        print(f"{player.name} accuses {character_name}, with the {weapon_name}, in the {room_name}!")

        if self.solution.matches(character_name, weapon_name, room_name):
            self.winner = player
            print(f"That is correct! {player.name} solved the murder.")
        else:
            print("That is wrong.")
            self.eliminate(player)

    def eliminate(self, player):
        # the player can not move, suggest or win any more
        # they still show cards when they can refute a suggestion
        player.is_active = False
        print(f"{player.name} is out of the game but still has to refute suggestions.")

        # if only one player is still in the game that player wins
        active = self.active_players()
        if len(active) == 1:
            self.winner = active[0]
            print(f"{self.winner.name} is the only player left.")

    def active_players(self):
        # the players who are still in the game
        active = []
        for player in self.players:
            if player.is_active:
                active.append(player)
        return active

    def show_game_over(self):
        self.print_title("Game over")
        print(f"{self.winner.name} wins!")
        print(
            f"The murder was done by {self.solution.character.name}, "
            f"with the {self.solution.weapon.name}, in the {self.solution.room.name}."
        )

    def player_of(self, character):
        # the Player who controls this character piece or None
        for player in self.players:
            if player.character is character:
                return player
        return None

    def human_count(self):
        # how many of the players are humans
        count = 0
        for player in self.players:
            if not player.is_ai:
                count += 1
        return count

    def pass_keyboard(self, player):
        # with more than one human hide the screen and wait until this player is ready
        # this stops the other humans from reading this player's cards
        # nobody is the viewer while the keyboard is passed so HISTORY can not show a card
        self.viewer_name = None
        if self.human_count() < 2:
            return
        self.hide_screen()
        self.ask(f"Pass the keyboard to {player.name} and press Enter: ")

    def hide_screen(self):
        # blank lines push private information off the screen
        # this is only needed when more than one human shares the keyboard
        if self.human_count() < 2:
            return
        for _ in range(50):
            print()

    def end_turn(self, player):
        # after a computer's turn the humans press Enter to read on
        # after a human's turn the screen is hidden for the next human
        # if someone already won there is nothing to wait for
        if self.winner is not None:
            return
        if player.is_ai and self.human_count() > 0:
            self.ask("Press Enter to continue: ")
        elif not player.is_ai and self.human_count() > 1:
            self.ask("Press Enter to end your turn: ")
            self.hide_screen()

    def show_history(self):
        # the suggestions so far written for the human who is looking at the screen
        print()
        print("Suggestions so far:")
        print(self.log.history_text(self.viewer_name))
        if self.viewer_name is not None:
            print(self.log.shown_to_text(self.viewer_name))
        print()

    def print_title(self, text):
        # a heading with a line under it
        print()
        print(text)
        print("-" * len(text))
        print()

    def ask(self, prompt):
        # asks for one line of text and returns it without extra spaces
        # typing QUIT at any prompt ends the game
        # typing HISTORY shows the suggestions so far and then asks again
        while True:
            try:
                answer = input(prompt).strip()
            except EOFError:
                # no more input 
                raise QuitGame()

            if answer.upper() == "QUIT":
                raise QuitGame()
            if answer.upper() == "HISTORY":
                self.show_history()
                continue
            return answer

    def ask_number(self, prompt, lowest, highest):
        # keeps asking until the player types a whole number in the range
        while True:
            answer = self.ask(prompt)
            if answer.isdigit() and lowest <= int(answer) <= highest:
                return int(answer)
            print(f"Please type a number from {lowest} to {highest}.")

    def ask_choice(self, prompt, options):
        # shows a numbered list, the player types the number or the full name
        # gives back the position of the chosen option in the list
        print(prompt)
        number = 1
        for option in options:
            print(f"  {number}. {option}")
            number += 1

        lowered_options = []
        for option in options:
            lowered_options.append(option.lower())

        while True:
            answer = self.ask("Your choice: ")
            if answer.isdigit() and 1 <= int(answer) <= len(options):
                return int(answer) - 1
            if answer.lower() in lowered_options:
                return lowered_options.index(answer.lower())
            print(f"Please type a number from 1 to {len(options)}, or the full name.")
