import json


if __name__ == "__main__":
    with open("analysis2.txt") as f:
        lines = f.readlines()
    dicts = [json.loads(line) for line in lines]
    for my_dict in dicts:
        for word, info in my_dict.items():
            info["word"] = word
    flattened_dicts = [list(my_dict.values())[0] for my_dict in dicts]
    sorted_max = sorted(flattened_dicts, key=lambda line: line["max"])
    sorted_mean = sorted(flattened_dicts, key=lambda line: line["mean"])
    sorted_n_groups = sorted(
        flattened_dicts, key=lambda line: line["n groups"], reverse=True
    )

    with open("analysis_max.txt", "w") as f:
        f.writelines([json.dumps(item) + "\n" for item in sorted_max])

    with open("analysis_mean.txt", "w") as f:
        f.writelines([json.dumps(item) + "\n" for item in sorted_mean])

    with open("analysis_n_groups.txt", "w") as f:
        f.writelines([json.dumps(item) + "\n" for item in sorted_n_groups])
