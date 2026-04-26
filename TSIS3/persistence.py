import json

FILE = "leaderboard.json"


def load_scores():
    try:
        with open(FILE, "r") as f:
            return json.load(f)
    except:
        return []


def save_score(name, score):
    data = load_scores()

    data.append({
        "name": name,
        "score": score
    })

    # сортировка
    data = sorted(data, key=lambda x: x["score"], reverse=True)

    # топ 10
    data = data[:10]

    with open(FILE, "w") as f:
        json.dump(data, f, indent=4)