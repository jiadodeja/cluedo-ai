# A player controls one character piece and holds cards 


class Player:

    def __init__(self, character):
        self.character = character  # the CharacterToken this player moves
        self.name = character.name
        self.hand = []              # the cards this player holds

        # False after a wrong accusation
        # an inactive player can not move, suggest or accuse but still refutes
        self.is_active = True

        # True for a computer player, AIPlayer sets this to True
        self.is_ai = False

        # True when another player's suggestion pulled this player into a room
        # On the next turn this player may stay and suggest without moving
        self.was_moved_by_suggestion = False

    def receive_cards(self, cards):
        self.hand.extend(cards)

    def matching_cards(self, card_names):
        # the cards in this hand that are named in card_names
        # when a suggestion is checked these are the cards this player could show
        matches = []
        for card in self.hand:
            if card.name in card_names:
                matches.append(card)
        return matches

    def hand_text(self):
        # The hand as text, grouped by card type
        sorted_hand = sorted(self.hand, key=lambda card: (card.card_type, card.name))
        texts = []
        for card in sorted_hand:
            texts.append(f"{card.name} ({card.card_type})")
        return ", ".join(texts)
