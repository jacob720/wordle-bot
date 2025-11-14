import json
import numpy as np

if __name__ == "__main__":
    filepath = "games2.txt"
    with open(filepath) as f:
        lines = f.readlines()
    games = {}
    games_list = [json.loads(line) for line in lines]

    for game in games_list:
        games.update(game)
    guesses_info = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0}
    for game in games.values():
        if game["n"] in guesses_info.keys():
            guesses_info[game["n"]] += 1
    mean = round(float(np.mean([game["n"] for game in games.values()])), 2)

    print(guesses_info)
    print(f"mean: {mean}")

    with open("games2_analysis.txt", "w") as f:
        f.writelines([json.dumps(guesses_info) + "\n", f"mean: {mean}\n", "\n"] + lines)

    frequencies = {}
    for game in games.values():
        for word in game["guesses"][:-1]:
            if word in frequencies.keys():
                frequencies[word] += 1
            else:
                frequencies[word] = 1
    with open("game2_frequencies.txt", "w") as f:
        f.writelines(
            [
                f"{word}: {frequency}\n"
                for word, frequency in sorted(frequencies.items(), key=lambda x: x[1])
            ]
        )

    with open("good_guesses.txt", "w") as f:
        f.writelines(
            [f"{word}\n" for word in sorted(frequencies.keys(), key=lambda x: x[1])]
        )
