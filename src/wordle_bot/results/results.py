from collections.abc import Generator
from dataclasses import dataclass

import numpy as np
from bidict import bidict
from tqdm import tqdm

from wordle_bot.colours import COLOUR_TO_CODE, Colour
from wordle_bot.utils.utils import get_possible_answers, get_possible_guesses


@dataclass
class Result:
    word: str
    colours: tuple[Colour, Colour, Colour, Colour, Colour]
    ternary: int

    def __iter__(self) -> Generator[Colour]:
        yield from self.colours


class ResultsLookup:
    def __init__(
        self, filepath: str = "src/wordle_bot/results/results_lookup.npy", answer=None
    ):
        self.possible_answers = get_possible_answers()
        self.possible_guesses = get_possible_guesses()
        self.answers_index = {}
        self.guesses_index = {}
        self.ternary_to_result = bidict({i: from_ternary(i) for i in range(243)})
        self.fill_results_lookup(filepath)
        self.answer = None

    def fill_results_lookup(self, filepath=None):
        if filepath:
            self.lookup = np.load(filepath)
            for i, answer in enumerate(tqdm(self.possible_answers)):
                for j, guess in enumerate(self.possible_guesses):
                    self.answers_index[answer] = i
                    self.guesses_index[guess] = j
        else:
            self.lookup = np.full(
                (len(self.possible_answers), len(self.possible_guesses)), -1
            )
            for i, answer in enumerate(tqdm(self.possible_answers)):
                for j, guess in enumerate(self.possible_guesses):
                    result = self.calculate_result(answer, guess)
                    self.lookup[i][j] = result.ternary
                    self.answers_index[answer] = i
                    self.guesses_index[guess] = j

    def get_encoded_result(self, answer, guess) -> int:
        try:
            return self.lookup[self.answers_index[answer]][self.guesses_index[guess]]
        except IndexError:
            return self.calculate_result(answer, guess).ternary

    def get_result(self, answer, guess) -> Result:
        ternary = self.get_encoded_result(answer, guess)
        return Result(
            word=guess, colours=self.ternary_to_result[ternary], ternary=ternary
        )

    def save_lookup_to_file(self, filepath: str):
        np.save(filepath, self.lookup)

    def calculate_result(self, answer: str, guess: str) -> Result:
        def _remove_letters(string: str, letters_to_remove: str) -> str:
            s_list = list(string)
            for letter in letters_to_remove:
                s_list.remove(letter)
            return "".join(s_list)

        used = ""
        result = [Colour.GREY] * 5

        for i, letter in enumerate(guess):
            if letter == answer[i]:
                result[i] = Colour.GREEN
                used += letter

        for i, letter in enumerate(guess):
            if result[i] is Colour.GREY:
                if letter in _remove_letters(answer, used):
                    result[i] = Colour.YELLOW
                    used += letter
        result = Result(
            word=guess,
            colours=tuple(result),
            ternary=self.ternary_to_result.inv[tuple(result)],
        )
        return result


def from_ternary(number: int) -> list[Colour]:
    result = [Colour.GREY, Colour.GREY, Colour.GREY, Colour.GREY, Colour.GREY]
    for i in range(4, -1, -1):
        if number >= pow(3, i) * 2:
            result[i] = Colour.GREEN
            number -= pow(3, i) * 2
        elif number >= pow(3, i):
            result[i] = Colour.YELLOW
            number -= pow(3, i)
    return tuple(result)


def format_result(result: Result):
    letters = []
    for i, colour in enumerate(result):
        letters.append(f"{COLOUR_TO_CODE[colour]}{result.word[i]}\033[0m")
    return "".join(letters)


lookup = ResultsLookup()
