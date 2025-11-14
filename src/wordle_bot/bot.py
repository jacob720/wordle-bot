from dataclasses import dataclass
import json

import numpy as np
from tqdm import tqdm

from wordle_bot.game import Game
from wordle_bot.results.results import Result, lookup
from wordle_bot.utils.utils import (
    get_good_guesses,
    get_possible_answers,
    get_possible_guesses,
)


class Bot:
    def __init__(self, hard_mode=False, quick_mode=False):
        self.hard_mode = hard_mode
        self.quick_mode = quick_mode
        self.possible_guesses = tuple(get_possible_guesses())
        self.good_guesses = tuple(get_good_guesses())
        self.reset()
        self.lookup = lookup

    def reset(self):
        self.possible_answers = get_possible_answers()
        self.results: list[Result] = []

    def is_guess_possible(self, result: Result, guess: str):
        return self.lookup.get_encoded_result(guess, result.word) == result.ternary

    def get_possible_remaining_answers(
        self, possible_answers: set[str], result: Result
    ):
        new_possible_answers = {
            word for word in possible_answers if self.is_guess_possible(result, word)
        }
        return new_possible_answers

    @staticmethod
    def get_n_possible_remaining_answers(
        possible_answers: set[str], result: Result, stop_at: int | None = None
    ):
        if stop_at is None:
            return sum(Bot.is_guess_possible(result, word) for word in possible_answers)
        n = 0
        for word in possible_answers:
            if Bot.is_guess_possible(result, word):
                n += 1
            if n == stop_at:
                break
        return n

    def have_go(self, go: Result):
        self.results.append(go)
        self.possible_answers = self.get_possible_remaining_answers(
            self.possible_answers, go
        )
        return self.look(quick=self.quick_mode)

    def look(self, quick=False):
        if len(self.possible_answers) == 1:
            print(f"possible answers: {self.possible_answers}")
            return list(self.possible_answers)
        best_words = []
        lowest_mean = None
        list_to_search = (
            self.possible_answers if self.hard_mode else self.possible_guesses
        )
        for word in tqdm(list_to_search):
            stop_at = lowest_mean + 1 if lowest_mean is not None and quick else None
            max_n_possible_answers, mean_n_possible_answers, n_groups = (
                self.simulate_guess(word, stop_at=stop_at)
            )
            if lowest_mean is None:
                lowest_mean = mean_n_possible_answers
            if mean_n_possible_answers <= lowest_mean * 1.1:
                word_info = WordInfo(
                    word=word,
                    max=max_n_possible_answers,
                    mean=mean_n_possible_answers,
                    n_groups=n_groups,
                )
                if lowest_mean * 0.9 < mean_n_possible_answers < lowest_mean * 1.1:
                    best_words.append(word_info)
                elif mean_n_possible_answers < lowest_mean:
                    best_words = [word_info]
                    lowest_mean = mean_n_possible_answers

        best_possible_words = {word_info.word for word_info in best_words} & set(
            self.possible_answers
        )
        if best_possible_words:
            best_words = [
                word_info
                for word_info in best_words
                if word_info.word in best_possible_words
            ]
        print(
            f"possible answers: {self.possible_answers}"
            if len(self.possible_answers) <= 20
            else f"{len(self.possible_answers)} possible answers remaining."
        )
        print("best words:")
        for word in best_words:
            print(word.display())
        return best_words

    def analyse_all_words(self, filepath):
        list_to_search = self.possible_guesses
        words_info = self.read_words_from_file(filepath)
        list_to_search = [
            word for word in self.possible_guesses if word not in words_info.keys()
        ]
        for word in tqdm(list_to_search):
            max_n_possible_answers, mean_n_possible_answers, n_groups = (
                self.simulate_guess(word)
            )
            self.write_to_file(
                filepath,
                word,
                max_n_possible_answers,
                mean_n_possible_answers,
                n_groups,
            )

    def simulate_guess(
        self, guess: str, stop_at: int | None = None
    ) -> tuple[int, float, int]:
        possible_answers_groups = []
        for answer in self.possible_answers:
            if any(answer in group for group in possible_answers_groups):
                continue

            result = self.lookup.get_result(answer, guess)
            possible_answers = self.get_possible_remaining_answers(
                self.possible_answers, result
            )
            if len(possible_answers) == stop_at:
                return len(possible_answers), None, None

            possible_answers_groups.append(possible_answers)

        size_of_groups = [len(group) for group in possible_answers_groups]
        n_groups = len(size_of_groups)
        sizes_with_repeats = [size for size in size_of_groups for _ in range(size)]

        max_n_possible_answers = int(max(size_of_groups))
        mean_n_possible_answers = np.mean(sizes_with_repeats)
        return max_n_possible_answers, mean_n_possible_answers, n_groups

    @staticmethod
    def write_to_file(filepath: str, word, max, mean, n):
        with open(filepath, "a") as f:
            f.write(
                json.dumps({word: {"max": max, "mean": mean, "n groups": n}}) + "\n"
            )

    @staticmethod
    def read_words_from_file(filepath: str):
        main_dict = {}
        try:
            with open(filepath) as f:
                for line in f.readlines():
                    main_dict = main_dict | json.loads(line)
        except FileNotFoundError:
            pass
        return main_dict


class WordInfo:
    word: str
    max: int
    mean: float
    n_groups: int

    def __init__(self, word, max, mean, n_groups):
        self.word = word
        self.max = max
        self.mean = mean
        self.n_groups = n_groups
        self.score = 101 - self.mean

    def display(self):
        return f"{self.word} - max: {self.max}, mean: {round(self.mean, 2)}, n groups: {self.n_groups}, score: {round(self.score, 2)}"
