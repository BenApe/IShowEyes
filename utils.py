import json

def loadjson(fn: str):
    fp = f"{fn}.json"
    data = {}

    try:
        with open(fp, "r") as file:
            data = json.load(file)

    except Exception as e:
        print(f"Error loading file {fp}: {e}")

    return data

def savejson(fn: str, data):
    fp = f"{fn}.json"

    try:
        with open(fp, "w") as file:
            json.dump(data, file, indent=4)

    except Exception as e:
        print(f"Error saving {fp}: {e}")