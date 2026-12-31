import random

from constants import CHARACTER_NAMES, WEAPON_NAMES, ROOM_NAMES


class Card:
    def __init__(self, name, card_type):
        self.name = name
        self.card_type = card_type  # "Character", "Weapon" or "Room"


class Solution:
    # the three cards in the envelope
    def __init__(self, character, weapon, room):
        self.character = character
        self.weapon = weapon
        self.room = room

    def matches(self, character_name, weapon_name, room_name):
        # true when all three names are the cards in the envelope
        if self.character.name != character_name:
            return False
        if self.weapon.name != weapon_name:
            return False
        if self.room.name != room_name:
            return False
        return True


class Deck:
    def __init__(self):
        self.characters = []
        for name in CHARACTER_NAMES:
            self.characters.append(Card(name, "Character"))

        self.weapons = []
        for name in WEAPON_NAMES:
            self.weapons.append(Card(name, "Weapon"))

        self.rooms = []
        for name in ROOM_NAMES:
            self.rooms.append(Card(name, "Room"))

        # all 21 cards
        self.cards = self.characters + self.weapons + self.rooms

    def draw_solution(self):
        # pick one of each type and take them out of the deck
        character = random.choice(self.characters)
        weapon = random.choice(self.weapons)
        room = random.choice(self.rooms)

        self.cards.remove(character)
        self.cards.remove(weapon)
        self.cards.remove(room)

        return Solution(character, weapon, room)

    def deal(self, number_of_players):
        # shuffle then give out the cards one at a time
        # if they don't divide evenly the first players get an extra card
        random.shuffle(self.cards)

        hands = []
        for i in range(number_of_players):
            hands.append([])

        for i in range(len(self.cards)):
            hands[i % number_of_players].append(self.cards[i])

        self.cards = []
        return hands
