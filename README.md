# Cluedo AI

This is my Cluedo game in Python. You play it in the terminal. You can play with friends on one keyboard, play against the computer, or let the computers play each other.

The computer players keep a clue sheet. They use it to work out who did the murder.

## How to run it

You need Python 3. You don't need to install anything else.

1. Clone the repo:
   ```
   git clone https://github.com/jiadodeja/cluedo-ai.git
   ```
2. Go into the folder:
   ```
   cd cluedo-ai
   ```
3. Start the game:
   ```
   python main.py
   ```
   On some computers you have to type `python3` instead of `python`.

## Starting a game

The game asks you a few things first:

1. How many players there are (2 to 6)
2. Which character each player is, and if it is a human or the computer
3. If a computer is playing, if you want to see what the computers think. Pick No for a normal game. Yes shows their cards, so it is only for testing.

## How to play

- On your turn the board and your cards are printed. Characters show up as 2 letters, like `Sc` for Miss Scarlett.
- If you are in a hallway, press Enter to roll the die.
- Type your move like `UP 2` or `RIGHT 3`.
- When you walk into a room, you make a suggestion. You pick a character and a weapon. The room is the one you are standing in.
- The other players try to refute it, one at a time. The first player who has one of the 3 cards shows you one. Only you can see it. If nobody has one, the game says so.
- You can accuse at the start of your turn, while you are walking, and right after a suggestion.
- A right accusation wins. A wrong one puts you out of the game. You can't move or win any more, but you still have to show cards.
- If only one player is left, that player wins. This is my own rule.
- If 2 or more humans play, the screen clears before each private turn so nobody sees your cards.

## Commands

| Command | What it does |
| --- | --- |
| `UP 2`, `DOWN 1`, `LEFT 3`, `RIGHT 2` | move that many squares |
| `MAP` | show the board again |
| `DONE` | end your move early |
| `ACCUSE` | make an accusation while you walk |
| `HISTORY` | show all the suggestions so far |
| `QUIT` | stop the game |

## How the computer player works

The computer never looks at other hands or at the hidden cards. It only uses its own cards and what it sees in suggestions.

It keeps a clue sheet in `knowledge.py`. The sheet tracks:

- which cards it knows each player has
- which cards each player can't have
- clues like "this player has at least one of these 3 cards"
- which characters, weapons and rooms could still be the murder cards

After each suggestion it learns something new and crosses cards off. When only one character, one weapon and one room are left, it accuses.

To move, it finds the shortest path to a room that could still be the murder room. It follows the same move rules as a human, so it can't cheat.

## Testing

`run_simulation.py` plays games with only computer players. Every game uses its own fixed seed, so you get the same numbers every time.

```
python run_simulation.py          plays 2000 games
python run_simulation.py 500      plays 500 games
```

My results:

| Games | Ended with a right accusation | Stalled | Crashed | Turns per game |
| --- | --- | --- | --- | --- |
| 2000 | 2000 | 0 | 0 | min 3, average 33.9, max 78 |
| 20000 | 20000 | 0 | 0 | average 33.7, max 94 |

Testing by hand missed a bug that the simulation found. Once a computer knew the murder room, it visited every room. In a 2 player game, two computers could bounce between rooms forever. With the old code, 5 of 20000 games got stuck. I fixed it so the computer only wants rooms that could still be the murder room.

## Playing the same game again

The game has no seed menu. To get the same game every time, start it like this:

```
python -c "import random; random.seed(289); import main; main.main()"
```

## Files

| File | What it does |
| --- | --- |
| `main.py` | starts the game |
| `game.py` | the turns, menus, suggestions, refutations and accusations |
| `ai_player.py` | the computer player |
| `knowledge.py` | the computer player's clue sheet |
| `suggestion_log.py` | the list that `HISTORY` shows |
| `movement.py` | checks that a move is allowed |
| `board.py` | the board, rooms and doors |
| `pieces.py` | the character and weapon pieces |
| `cards.py` | the cards, the deck and the hidden solution |
| `player.py` | a player and their cards |
| `constants.py` | names, the board map and other fixed values |
| `run_simulation.py` | plays many computer-only games |

## Things it can't do

- The computer picks its suggestions at random from the cards that could still be the murder cards.
- It doesn't use how many cards each player has.
- It doesn't use another player's wrong accusation, and `HISTORY` doesn't list accusations.
