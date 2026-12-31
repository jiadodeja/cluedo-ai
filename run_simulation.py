# plays many games with only computer players and counts what happens
# python run_simulation.py        plays 2000 games
# python run_simulation.py 500    plays 500 games
# every game uses its own fixed seed so the numbers are the same every time

import builtins
import contextlib
import io
import random
import sys

from constants import CHARACTER_NAMES
from game import Game

# a game that goes past this many turns is counted as stalled
TURN_LIMIT = 1000


class TooLong(Exception):
    # raised when a game goes past the turn limit
    pass


class LimitedGame(Game):
    # the normal game, but it stops if it runs for too long

    def play_turn(self, player):
        if self.turn_number >= TURN_LIMIT:
            raise TooLong()
        super().play_turn(player)


def make_answers(chooser):
    # the answers to the setup questions, every character is played by the computer
    # gives back (number of players, list of answers)
    player_count = chooser.randint(2, 6)
    answers = [str(player_count)]
    available = list(CHARACTER_NAMES)
    for _ in range(player_count):
        index = chooser.randrange(len(available))
        answers.append(str(index + 1))  # which character
        answers.append("2")             # 2 means the computer plays it
        available.pop(index)
    answers.append("1")                 # 1 means do not show what the computers think
    return player_count, answers


def play_one_game(seed):
    # gives back (number of players, how it ended, turns played, text the game printed)
    chooser = random.Random(seed)
    player_count, answers = make_answers(chooser)
    random.seed(seed)

    def fake_input(prompt=""):
        # the setup questions are the only ones that are asked
        return answers.pop(0)

    game = LimitedGame()
    printed = io.StringIO()
    real_input = builtins.input
    # use the fake input so the game does not wait for typing
    builtins.input = fake_input
    ending = "finished"
    try:
        with contextlib.redirect_stdout(printed):
            game.run()
    except TooLong:
        ending = "stalled"
    except Exception:
        ending = "crashed"
    finally:
        builtins.input = real_input

    return player_count, ending, game.turn_number, printed.getvalue()


def main():
    total = 2000
    if len(sys.argv) > 1:
        total = int(sys.argv[1])

    stalled = 0
    crashed = 0
    correct = 0
    wrong = 0
    invalid = 0
    turns_list = []
    turns_by_players = {}

    for seed in range(1, total + 1):
        player_count, ending, turns, printed = play_one_game(seed)

        if ending == "stalled":
            stalled += 1
            continue
        if ending == "crashed":
            crashed += 1
            continue

        if "That is correct!" in printed:
            correct += 1
        if "That is wrong." in printed:
            wrong += 1
        if "The computer made an invalid move" in printed:
            invalid += 1

        turns_list.append(turns)
        if player_count not in turns_by_players:
            turns_by_players[player_count] = []
        turns_by_players[player_count].append(turns)

    print(f"games played: {total}")
    print(f"ended with a correct accusation: {correct}")
    print(f"stalled (more than {TURN_LIMIT} turns): {stalled}")
    print(f"crashed: {crashed}")
    print(f"wrong accusations: {wrong}")
    print(f"invalid computer moves: {invalid}")

    if len(turns_list) > 0:
        average = sum(turns_list) / len(turns_list)
        print(f"turns per game: min {min(turns_list)}, average {average:.1f}, max {max(turns_list)}")
        print("average turns by number of players:")
        for player_count in sorted(turns_by_players):
            games = turns_by_players[player_count]
            print(f"  {player_count} players: {sum(games) / len(games):.1f} ({len(games)} games)")


if __name__ == "__main__":
    main()
