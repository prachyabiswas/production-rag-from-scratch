"""Will the model fit on the card, and how long will people wait? Do these sums before you buy.

    python -m legalrag.private.sizing"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Model:
    name: str
    files_gib: float             # size of the weight files
    kib_per_token: float         # memory for one token of context while it is being read
    fixed_mib: float = 0.0       # memory per conversation that does not grow with its length


@dataclass(frozen=True)
class Load:
    count: int                   # how many run at the same time
    tokens: int                  # question, sources and answer together


@dataclass(frozen=True)
class Speed:
    """Tokens per second. Measure them on your own card, with your own prompt lengths."""
    read_one: float              # reading, one request alone
    read_all: float              # reading, all requests together
    write_one: float             # writing, one request alone
    write_each: float            # writing, for each request when the card is full


def kib_per_token(layers, kv_heads, head_size, bytes_per_number=2):
    """The two tables, keys and values, that a transformer keeps for every token."""
    return 2 * layers * kv_heads * head_size * bytes_per_number / 1024


def memory(model, loads, other_gib):
    """What has to be on the card at the busiest moment, in GiB."""
    growing = sum(x.count * x.tokens for x in loads) * model.kib_per_token / 1024**2
    fixed = sum(x.count for x in loads) * model.fixed_mib / 1024
    rows = {"model files": model.files_gib, "context of all requests": growing,
            "fixed part of each request": fixed, "search models and software": other_gib}
    return rows | {"total": sum(rows.values())}


def places(model, tokens, free_gib):
    """How many requests of this length fit into the free memory."""
    return int(free_gib // (tokens * model.kib_per_token / 1024**2 + model.fixed_mib / 1024))


def seconds(speed, prompt, answer, extra=1.5):
    """One request on an idle card. `extra` is search, reranking and checking."""
    return prompt / speed.read_one + answer / speed.write_one + extra


def seconds_last(speed, prompt, answer, together, extra=1.5):
    """The last of several requests that arrive in the same moment."""
    return together * prompt / speed.read_all + answer / speed.write_each + extra


def chance_to_wait(people, pause_s, answer_s, limit):
    """Share of questions that find every place taken. Each person asks, reads the answer, and asks
    again after a pause (exponential times, the finite-source queue)."""
    weight = [1.0]
    for n in range(people):
        busy = min(n + 1, limit)
        weight.append(weight[-1] * (people - n) / pause_s * answer_s / busy)
    asking = [w * (people - n) for n, w in enumerate(weight)]    # who can still ask in state n
    return sum(asking[limit:]) / sum(asking)


def running(people, pause_s, answer_s, limit):
    """Average number of requests in the system."""
    weight = [1.0]
    for n in range(people):
        weight.append(weight[-1] * (people - n) / pause_s * answer_s / min(n + 1, limit))
    return sum(n * w for n, w in enumerate(weight)) / sum(weight)


# The worked example of chapter 23: a 27B model in 8 bits on one 72 GB card.
EXAMPLE = Model("27B, 8-bit", files_gib=28.8, kib_per_token=64, fixed_mib=144)
LOADS = (Load(6, 16_384), Load(2, 32_768))
SPEED = Speed(read_one=2_000, read_all=3_543, write_one=43.2, write_each=31.9)


if __name__ == "__main__":
    for name, gib in memory(EXAMPLE, LOADS, other_gib=11.0).items():
        print(f"{name:28s}{gib:7.1f} GiB")
    print(f"one request alone           {seconds(SPEED, 8_000, 450):7.1f} s")
    last = seconds_last(SPEED, 8_000, 450, 6)
    print(f"last of six at once         {last:7.1f} s")
    for pause in (60, 120, 180, 300):
        print(f"18 people, pause {pause:3d} s     {running(18, pause, last, 6):7.1f} running, "
              f"{chance_to_wait(18, pause, last, 6):4.0%} must wait")
