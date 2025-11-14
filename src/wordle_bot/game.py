import json

import numpy as np
from tqdm import tqdm

from wordle_bot.results.results import Result, lookup
from wordle_bot.utils.utils import get_possible_answers, get_possible_guesses


class Game:
    possible_answers = get_possible_answers()
    possible_guesses = get_possible_guesses()
    have_co_calculate = 0
    already_calculated = 0

    def __init__(self, word: str | None = None, strict=True):
        self.strict = strict
        self.lookup = lookup
        self.word = word
        if self.word:
            self.reset(word)

    def fill_results_lookup(self):
        for answer in tqdm(self.possible_answers):
            for guess in self.possible_guesses:
                self.calculate_result(answer, guess)
        np.save("results_lookup.npy", self.all_results)
        self.lookup_filled = True

    def reset(self, word: str):
        word = word.upper()
        if self.strict:
            assert word in self.possible_answers, f"{word} is not a valid word"
        self.word = word
        self.guesses = []

    def guess(self, guess: str) -> Result:
        if self.word is None:
            raise ValueError("Must set Game class with a word before making a guess")
        assert len(guess) == 5
        guess = guess.upper()
        self.guesses.append(guess)
        return self.get_result(self.word, guess)

    def get_result(self, answer: str, guess: str) -> Result:
        return self.lookup.get_result(answer, guess)

    def write_game(self, filepath: str):
        with open(filepath, "a") as f:
            f.write(
                json.dumps(
                    {self.word: {"guesses": self.guesses, "n": len(self.guesses)}}
                )
                + "\n"
            )
