Cluedo Game - Part 2
CS 670 Project 2

A text version of the board game Cluedo that you play in the terminal.
Part 2 has everything from Part 1 which is the setup, moving around the board and making suggestions).
It adds refutations, accusations and an AI player.
You can play with humans, computers or a mix of both.

What you need:
- Python 3

How to run it:
1. Unzip JiaDodeja_Project2_SourceCode. 
2. Open a terminal in the folder that has main.py. You can also open any terminal and go there with: cd path\to\JiaDodeja_Project2_SourceCode
3. Type:  python main.py. On some computers you have to type python3 main.py instead. 

How to play:
- First it asks how many players (2 to 6), which character each player is, and if that
  player is a human or the computer.
- If a computer plays, it also asks if you want to see what the computers think. Pick No
  for a normal game. 'Yes' shows their cards so you can use it to test the AI's thinking.
- On a human turn the board and your cards are printed. Characters show up as 2 letters like Sc for Miss Scarlett.
- If you start in the hallway, press Enter to roll the die.
- Type your move like this: UP 2, RIGHT 2. Short forms work too: U 2, R 2. 
  The directions are UP, DOWN, LEFT and RIGHT.
- You can also type MAP to see the board again, DONE to end your move early or ACCUSE to
  make an accusation while you walk.
- Walking through a door puts you in the room and then you make a suggestion.
  The room is always the room you are in, so you only pick a character and a weapon.
- Then the other players try to refute it in turn order. The first player who has one of
  the 3 cards shows you one of them and only you see which one. If nobody has one, the
  game says so.
- If you start your turn in a room you can roll and leave, take a secret passage
  if the room has one, or stay and suggest if another player pulled you in.
- You can make an accusation at the start of your turn and right after a suggestion.
  Pick a character, a weapon and a room. A right accusation wins the game.
  A wrong one eliminates you. You can not move, suggest or win any more, but you still
  show cards. If only one player is left, that player wins.
- If 2 or more humans play, the screen is cleared and the game asks you to pass the
  keyboard before a private turn.
- The computer players never look at other hands or the hidden cards. They only use their
  own cards and what they see in suggestions. They only accuse when they are sure.
- Type HISTORY at any prompt to see the suggestions made so far.
- Type QUIT at any prompt to stop the game.

The files:
main.py            starts the game
game.py            runs the turns, the menus, the suggestions, the refutations and the accusations
ai_player.py       the computer player, it picks moves, suggestions and accusations
knowledge.py       the computer player's clue sheet and how it works out cards
suggestion_log.py  the list of suggestions that HISTORY shows
movement.py        checks that a move is allowed
board.py           the board, the rooms and the doors
pieces.py          the character and weapon pieces
cards.py           the cards, the deck and the hidden solution
player.py          a player and the cards in their hand
constants.py       the names, the board map and the other fixed values
run_simulation.py  plays many games with only computer players and prints how they went (python run_simulation.py)
