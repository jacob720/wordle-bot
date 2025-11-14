def get_possible_answers():
    with open("src/wordle_bot/utils/possible_answers.txt") as f:
        return f.read().upper().splitlines()


def get_possible_guesses():
    with open("src/wordle_bot/utils/possible_guesses.txt") as f:
        return f.read().upper().splitlines()


def get_good_guesses():
    with open("good_guesses.txt") as f:
        return f.read().upper().splitlines()
