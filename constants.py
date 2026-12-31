# names of the characters 
# this order is also the turn order
CHARACTER_NAMES = [
    "Miss Scarlett",
    "Colonel Mustard",
    "Mrs. White",
    "Reverend Green",
    "Mrs. Peacock",
    "Professor Plum",
]

WEAPON_NAMES = [
    "Candlestick",
    "Dagger",
    "Lead Pipe",
    "Revolver",
    "Rope",
    "Wrench",
]

ROOM_NAMES = [
    "Kitchen",
    "Ballroom",
    "Conservatory",
    "Dining Room",
    "Billiard Room",
    "Library",
    "Lounge",
    "Hall",
    "Study",
]

# all 21 card names in one list
ALL_CARD_NAMES = CHARACTER_NAMES + WEAPON_NAMES + ROOM_NAMES

# two letters used to show each character on the map
CHARACTER_SYMBOLS = {
    "Miss Scarlett": "Sc",
    "Colonel Mustard": "Mu",
    "Mrs. White": "Wh",
    "Reverend Green": "Gr",
    "Mrs. Peacock": "Pe",
    "Professor Plum": "Pl",
}

# 24 columns wide and 25 rows tall
# each string is one row and each letter is one square
#   .  = hallway, players walk here
#   x  = blocked, nobody can stand here
#   a letter = part of a room 
# row 0 is the top and column 0 is the left side

BOARD = [
    "xxxxxxxxx.xxxx.xxxxxxxxx",  # row 0
    "KKKKKKx...BBBB...xCCCCCC",  # row 1
    "KKKKKK..BBBBBBBB..CCCCCC",  
    "KKKKKK..BBBBBBBB..CCCCCC",  
    "KKKKKK..BBBBBBBB..CCCCCC",  
    "KKKKKK..BBBBBBBB...CCCCx",  
    "xKKKKK..BBBBBBBB........",  
    "........BBBBBBBB.......x",  
    "x.................IIIIII",  
    "DDDDD.............IIIIII",  
    "DDDDDDDD..xxxxx...IIIIII",  
    "DDDDDDDD..xxxxx...IIIIII",  
    "DDDDDDDD..xxxxx...IIIIII",
    "DDDDDDDD..xxxxx........x",  
    "DDDDDDDD..xxxxx...LLLLLx",  
    "DDDDDDDD..xxxxx..LLLLLLL",  
    "x.........xxxxx..LLLLLLL",  
    ".................LLLLLLL",  
    "x........HHHHHH...LLLLLx",  
    "OOOOOOO..HHHHHH.........",  
    "OOOOOOO..HHHHHH........x",  
    "OOOOOOO..HHHHHH..SSSSSSS",  
    "OOOOOOO..HHHHHH..SSSSSSS",  
    "OOOOOOO..HHHHHH..SSSSSSS",  
    "OOOOOOx.xHHHHHHx.xSSSSSS",  # row 24
]

HALLWAY_SYMBOL = "."

# letter on the map = room
ROOM_LETTERS = {
    "K": "Kitchen",
    "B": "Ballroom",
    "C": "Conservatory",
    "D": "Dining Room",
    "I": "Billiard Room",
    "L": "Library",
    "O": "Lounge",
    "H": "Hall",
    "S": "Study",
}

# each door is two squares written as (row, column):
#   1) the door square inside the room
#   2) the hallway square right outside the door
# you can only enter a room by going from the outside square onto the door square
# the rest of the room edge is a wall.

ROOM_DOORS = {
    "Kitchen": [((6, 4), (7, 4))],
    "Ballroom": [
        ((5, 8), (5, 7)),
        ((5, 15), (5, 16)),
        ((7, 9), (8, 9)),
        ((7, 14), (8, 14)),
    ],
    "Conservatory": [((4, 18), (5, 18))],
    "Dining Room": [((12, 7), (12, 8)), ((15, 6), (16, 6))],
    "Billiard Room": [((9, 18), (9, 17)), ((12, 22), (13, 22))],
    "Library": [((14, 20), (13, 20)), ((16, 17), (16, 16))],
    "Lounge": [((19, 6), (18, 6))],
    "Hall": [((18, 11), (17, 11)), ((18, 12), (17, 12)), ((20, 14), (20, 15))],
    "Study": [((21, 17), (20, 17))],
}

# secret passages 
# the corner rooms have secret passages that connect them together
SECRET_PASSAGES = {
    "Study": "Kitchen",
    "Kitchen": "Study",
    "Conservatory": "Lounge",
    "Lounge": "Conservatory",
}

# where each character starts as (row, column)
START_POSITIONS = {
    "Miss Scarlett": (24, 7),
    "Colonel Mustard": (17, 0),
    "Mrs. White": (0, 9),
    "Reverend Green": (0, 14),
    "Mrs. Peacock": (6, 23),
    "Professor Plum": (19, 23),
}

# game settings
MIN_PLAYERS = 2
MAX_PLAYERS = 6
DICE_SIDES = 6
