import discord
import random

from utils import loadjson, savejson

class Markov():
    def __init__(self, server_id: int):
        self.server_id = server_id
        self.corpus = self.load_corpus()

        self.message_length = 16
        self.message_variance = 5

    def load_corpus(self):
        return loadjson(f"server_corpus/{self.server_id}")

    def save_corpus(self):
        savejson(f"server_corpus/{self.server_id}", self.corpus)

    def learn_message(self, message: str):
        msg_split = message.split()

        for i in range(len(msg_split) - 2):             # Loops through word pairs and adds them to the server corpus
            pair = f"{msg_split[i]} {msg_split[i + 1]}" # Make a pair
            self.corpus.setdefault(pair, [])            # Add pair to corpus
            self.corpus[pair].append(msg_split[i + 2])  # Add succeeding word to the pair's list

        self.save_corpus()

    def get_successors(self, word: str):
        pairs = [str(pair) for pair in self.corpus.keys()]
        pair_str = " ".join(pairs)

        if word not in pair_str:
            return None

        successors = []

        for pair in pairs:
            first, second = pair.split()
            if word == second:
                successors.extend(self.corpus[pair])

            elif word == first:
                successors.append(second)

        return successors

    def next_word(self, word: str = None, pair: list = None):
        successors = None
        if word != None:
            successors = self.get_successors(word)

        elif pair != None:
            if " ".join(pair) in self.corpus.keys():
                successors = self.corpus[" ".join(pair)]

            else:
                successors = self.get_successors(pair[1])

        if successors == None or successors == []:
            return None

        return random.choice(successors)

    def generate_message(self, message: str):
        msg_split = message.split()
        response = []
        max_len = self.message_length + random.randint(-self.message_variance, self.message_variance)

        # Try using a random pair from the message
        pairs = []
        for i in range(len(msg_split) - 1):
            pair = f"{msg_split[i]} {msg_split[i + 1]}"
            if pair in self.corpus.keys():
                pairs.append(pair)

        next_word = ""

        if pairs != []:
            first_pair = random.choice(pairs)
            next_word = self.next_word(pair=first_pair.split())
            response.append(next_word)

        else:
            seed = random.choice(msg_split)
            next_word = self.next_word(word=seed)
            next_word = next_word if next_word != None else "the"
            response.append(next_word)

        seed = next_word
        next_word = self.next_word(word=seed)
        if next_word == None:
            return " ".join(response)

        response.append(next_word)
        while len(response) <= max_len:
            seed = response[-2:]
            next_word = self.next_word(pair=seed)

            if next_word == None:
                break

            response.append(next_word)

            if next_word[-1] in [".", "?", "!"]:
                break

        return " ".join(response)

    def get_stats(self):
        num_conn = 0
        for pair, connections in self.corpus.items():
            num_conn += len(connections)

        return f"Word pairs: {len(self.corpus.keys())}\nConnections: {num_conn}"

        