import random

from utils import savejson, loadjson
from config import Config

'''
{
    "word1": {
        "word2": {
            "weight": 1,
            "successors": {
                "word3": 1,
                "word4": 2,
            }
        },
        "word5": {
            ...
        }
    }
}
'''

class Markov2():
    def __init__(self, server_id: int):
        self.server_id = server_id
        self.corpus = self.load_corpus()

        self.max_len = 20
        self.weight_cap = 10
        self.weight_decay = 0.8
        self.stopper = "&&:END"
        self.all_punctuation = [".", "!", "?", ";", ":", ","]
        self.end_punctuation = [".", "!", "?"]

    def load_corpus(self):
        return loadjson(f"server_corpus_2/{self.server_id}")

    def save_corpus(self):
        savejson(f"server_corpus_2/{self.server_id}", self.corpus)

    def split_message(self, message: str) -> list[str]:
        message = message.replace(self.stopper, ".").strip()
        for punct in self.all_punctuation:
            message = message.replace(punct, f" {punct}")

        return message.split()

    def join_message(self, message: list[str]) -> str:
        message: str = " ".join(message)
        for punct in self.all_punctuation:
            message = message.replace(f" {punct}", punct)

        return message.replace(self.stopper, "")

    def calc_weight(self, weight: int):
        new = weight + (self.weight_cap - weight) / 4
        return min(new, self.weight_cap)
    
    def learn_message(self, message: str):
        msg_split = self.split_message(message)

        if msg_split[-1] not in self.end_punctuation:
            msg_split.append(self.stopper)

        for i in range(len(msg_split)):
            first = msg_split[i]
            second = None if i >= len(msg_split) - 1 else msg_split[i + 1]
            third = None if i >= len(msg_split) - 2 else msg_split[i + 2]

            self.corpus.setdefault(first, {})

            if second == None:
                continue

            first_successors: dict = self.corpus[first]
            first_successors.setdefault(second, {"weight": 0, "successors": {}})

            second_successors: dict = first_successors[second]
            weight = second_successors["weight"]
            second_successors["weight"] = self.calc_weight(weight)

            if third != None:
                second_successors["successors"].setdefault(third, 0)
                weight = second_successors["successors"][third]
                second_successors["successors"][third] = self.calc_weight(weight)

            first_successors[second] = second_successors
            self.corpus[first] = first_successors

        self.save_corpus()

    def find_first_successors(self, word: str) -> dict | bool:
        if word in self.corpus:
            return self.corpus[word]

        if word.title() in self.corpus:
            return self.corpus[word.title()]

        if word.lower() in self.corpus:
            return self.corpus[word.lower()]

        if word.upper() in self.corpus:
            return self.corpus[word.upper()]

        return False

    def find_second_successors(self, word: str, successors: dict) -> dict | bool:
        if word in successors:
            return successors[word]

        if word.title() in successors:
            return successors[word.title()]

        if word.lower() in successors:
            return successors[word.lower()]

        if word.upper() in successors:
            return successors[word.upper()]

        return False

    def next_word(self, seed: list):
        first = {}
        second = {}

        if len(seed) == 0:
            return "the"

        if len(seed) == 1:
            first = self.find_first_successors(seed[0])

            if first == False:
                return self.stopper

            words = list(first.keys())
            weights = [word["weight"] for word in first.values()]

            return random.choices(words, weights, k=1)[0]

        else:
            a = seed[-2]
            b = seed[-1]

            first = self.find_first_successors(a)

            if first == False:
                return self.stopper

            second = self.find_second_successors(b, first)

            if second == False:
                return self.next_word([b])

            successors = second["successors"]
            words = list(successors.keys())
            weights = list(successors.values())

            return random.choices(words, weights, k=1)[0]

    def generate_message(self, message: str):
        for punct in self.end_punctuation:
            message = message.replace(punct, "")

        msg_split = self.split_message(message)
        weights = [self.weight_decay ** i for i in range(len(msg_split))]
        word_idx = random.choices(range(len(msg_split)), weights, k=1)[0]

        a = msg_split[word_idx]
        b = None if a == msg_split[-1] else msg_split[word_idx + 1]
        seed = [a, b] if b != None else [a]

        reply = [] if len(msg_split) > 1 else [a]
        c = self.next_word(seed)
        if c == self.stopper and len(reply) == 0:
            c = "the"
        seed.append(c)

        while len(reply) <= self.max_len:
            if c in self.end_punctuation:
                reply.append(c)
                break

            if c == self.stopper:
                break

            reply.append(c)
            c = self.next_word(seed)
            seed.append(c)

        return self.join_message(reply)

    def get_stats(self):
        connections = 0

        for vals in self.corpus.values():
            connections += len(vals)
            for word in vals.values():
                connections += len(word["successors"])

        return f"Words known: {len(self.corpus)}\nConnections: {connections}"