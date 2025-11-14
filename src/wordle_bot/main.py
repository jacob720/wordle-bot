from wordle_bot.bot import Bot
from wordle_bot.game import Game
from wordle_bot.results.results import format_result


def play_game(game: Game, bot: Bot, word: str, auto: bool = False):
    i = 1
    best_word = "OLATE"
    game.reset(word)
    bot.reset()
    while True:
        guess = input(f"Guess {i}: ").upper() if not auto else best_word

        if guess.upper() == "Q":
            break
        if guess not in bot.possible_guesses:
            print(f"Invalid guess: {guess}")
            continue
        if bot.hard_mode and guess not in bot.possible_answers:
            print("Hard mode is on! Must be a possible answer")
            continue

        result = game.guess(guess)
        print(format_result(result))
        if guess == game.word:
            print("Well done!")
            if auto:
                game.write_game(filepath="games2.txt")
            break
        best_words = bot.have_go(result)
        best_word = best_words[0]
        i += 1


if __name__ == "__main__":
    game = Game()
    bot = Bot(hard_mode=False)
    # bot.look(filepath="analysis.txt")
    play_game(game, bot, "rugby", False)
    # for word in game.possible_answers:
    #     play_game(game, bot, word, True)
