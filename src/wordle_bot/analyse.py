from wordle_bot.bot import Bot
from wordle_bot.game import Game

if __name__ == "__main__":
    game = Game("piano")
    # game.fill_results_lookup()
    assert game.lookup_filled
    bot = Bot(hard_mode=False)
    filepath = "analysis2.txt"
    bot.analyse_all_words(filepath=filepath)
