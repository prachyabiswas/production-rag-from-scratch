# 23. Choosing the model and the graphics card

*Three sums decide whether the project works: does it fit, how long does one person wait, and how often do people wait for each other?*

**After this chapter you can**

- calculate the memory that a local model needs at the busiest moment
- estimate the waiting time of the last of several simultaneous questions
- test a card before you buy it

## First sum: does it fit?

Four things share the memory of the card.

| Part | Depends on |
|---|---|
| The model files | Number of parameters times bits per parameter |
| The context of every running request | Tokens times memory per token |
| A fixed part per request | The kind of model, often zero |
| Everything else on the card | Embedding model, reranker, OCR, the serving software |

**Model files.** A model with $`P`$ billion parameters in $`b`$ bits needs about $`P\cdot b/8`$ GB. A model with 27 billion parameters in 8 bits needs about 27 GB, in 4 bits about half of it. Real files are a little larger, because some parts stay in higher precision.

**Context.** While a transformer reads, it keeps two tables for every token, called keys and values. Their size follows from the shape of the model, which stands in its configuration file:

```math
\text{bytes per token}=2\cdot\text{layers}\cdot\text{heads}_{kv}\cdot\text{head size}\cdot\text{bytes per number}
```

A model with 32 layers, 8 such heads of size 128, and 2 bytes per number needs $`2\cdot32\cdot8\cdot128\cdot2=131{,}072`$ bytes, or 128 KiB, for every single token. Ten thousand tokens are 1.2 GiB. This is why a long prompt costs users and not only seconds.

#### Worked example: Eighteen lawyers, six questions at once

The firm expects 18 active lawyers in the busiest hour and wants six questions to run at the same time, each with up to 16,384 tokens. Two long jobs that read whole bundles run in the background with 32,768 tokens each.

The candidate is a model with 27 billion parameters in 8 bits. Its files need 28.8 GiB ([public test of this model on this card](https://github.com/Deep-AI-Evo/qwen3.8-27b-q6k-fp8-rtx-pro5000-serving-benchmark)). It is a newer kind of model that needs only 64 KiB per token ([hardware notes for Qwen models](https://eurokommerz.at/blog/qwen-hardware-requirements/)), plus a fixed 144 MiB for each request.

| Part | Sum | GiB |
|---|---|---:|
| Model files | | 28.8 |
| Context | $`(6\cdot16384+2\cdot32768)\cdot64`$ KiB | 10.0 |
| Fixed part | $`8\cdot144`$ MiB | 1.1 |
| Search models 6.0, serving software 5.0 (estimates) | | 11.0 |
| **Total** | | **50.9** |

A card with 72 GB offers 71.7 GiB. It fits with room to spare. A card with 48 GB does not.

![What has to fit on the graphics card at the busiest moment](images/gpu_memory.svg)

*The same sum as a picture.*

## Second sum: how long does one person wait?

A model works in two phases. It **reads** the prompt fast, thousands of tokens per second. It **writes** the answer slowly, tens of tokens per second. When several requests run together, they share the reading speed, and each one writes a little slower.

```math
t_{\text{last}}=\frac{n\cdot\text{prompt}}{\text{reading speed}}+\frac{\text{answer}}{\text{writing speed of each}}+\text{search and checks}
```

#### Worked example: The last of six

8,000 tokens in, 450 tokens out, 1.5 seconds for search and checks. The speeds come from other people's tests of this model on this card: reading up to 3,543 tokens a second, writing 43 alone ([public test of this model on this card](https://github.com/Deep-AI-Evo/qwen3.8-27b-q6k-fp8-rtx-pro5000-serving-benchmark)), and about 32 for each when eight run together. That last value is our estimate from a test with a smaller 4-bit version ([llamaperf](https://llamaperf.com/gpu/rtx-pro-5000-blackwell-72gb)), less 15%.

**Alone.** A single prompt of this length is read at about 2,000 tokens a second (our estimate between two measured lengths): $`8000/2000+450/43.2+1.5=4.0+10.4+1.5=15.9`$ seconds.

**Last of six.** $`6\cdot8000/3543+450/31.9+1.5=13.5+14.1+1.5=29.2`$ seconds.

Writing takes most of the time when one person asks, and reading takes half when six ask at once. So there are three levers, and none of them is a bigger card: a smaller context ([chapter 12](12_context_budget.md)), shorter answers, and a progress message that tells people what is happening ([chapter 18](18_api_and_screen.md)).

## Third sum: how often do people wait for each other?

Eighteen people do not press the button in the same second. How many requests run depends on how often each person asks. If a person asks, reads the answer and thinks, then asks again, the queue formula in `sizing.py` gives:

| Pause between two questions of one person | Running on average | Share that finds all six places taken |
|---:|---:|---:|
| 1 minute | 6.9 | 60% |
| 2 minutes | 3.6 | 11% |
| 3 minutes | 2.5 | 2% |
| 5 minutes | 1.6 | below 1% |

[`legalrag/private/sizing.py`](../legalrag/private/sizing.py): The number of people is limited, so the formula differs from the one for a call centre. A simulation with 400,000 questions gave the same numbers.

<!-- from: legalrag/private/sizing.py -->
```python
def chance_to_wait(people, pause_s, answer_s, limit):
    """Share of questions that find every place taken. Each person asks, reads the answer, and asks
    again after a pause (exponential times, the finite-source queue)."""
    weight = [1.0]
    for n in range(people):
        busy = min(n + 1, limit)
        weight.append(weight[-1] * (people - n) / pause_s * answer_s / busy)
    asking = [w * (people - n) for n, w in enumerate(weight)]    # who can still ask in state n
    return sum(asking[limit:]) / sum(asking)
```

The table says what to ask the client: not “how many users?”, but “how many people work with it in the busiest hour, and how often does one of them ask?”

**Try your own numbers**

```bash
python -m legalrag.private.sizing
```

## Which model?

Do not start with a ranking on the internet. Start with your own test.

1. List the models that fit into the first sum with room for growth. Check the licence and the languages.
2. Run the golden set through each of them, with the same sources and the same prompt.
3. Count what your own checker says: how many answers pass at the first attempt, after one repair, and never.
4. Let a lawyer grade 50 answers of the best two without knowing which is which.
5. Try the same model in fewer bits. If the numbers stay, you have won memory for more users.

The citation checker of [chapter 13](13_answers_with_proof.md) is what makes a smaller local model acceptable. It cannot make the model clever. It makes sure that a weak answer is not shown as a strong one.

## Serving it

A serving program such as vLLM takes many requests, packs them together and speaks the OpenAI chat format, so `ChatModel` in this repository works with it unchanged.

**On the server**

```bash
vllm serve your-model --host 127.0.0.1 --max-model-len 32768 --max-num-seqs 8 \
     --gpu-memory-utilization 0.70 --no-enable-prefix-caching
export LLM_BASE_URL=http://127.0.0.1:8000/v1 LLM_MODEL=your-model
```

| Option | Why |
|---|---|
| `--host 127.0.0.1` | Only programs on the same machine may talk to the model. The gate stands in front of it |
| `--max-model-len`, `--max-num-seqs` | The two numbers from your first sum |
| `--gpu-memory-utilization` | Leaves memory for the search models on the same card |
| `--no-enable-prefix-caching` | See below |

**The cache is a memory.** To save time, a server keeps the beginning of earlier prompts. In a firm with walls this has two effects. Client text stays in memory longer than you think. And a prompt that begins like a colleague's is answered faster, which tells an attentive person that somebody asked about it. Switch the cache off, or give every matter its own secret salt, so that nothing is shared between matters ([vLLM documentation, prefix caching](https://docs.vllm.ai/en/latest/design/prefix_caching/)).

## Test the card before you buy it

1. Rent the same card, or the closest one that you can find, by the hour from a cloud provider. Use invented documents only.
2. Send prompts of your real length, first one, then six, then twelve at a time.
3. Write down reading speed, writing speed, memory, and the time of the slowest answer.
4. Put these four numbers into `sizing.py`. Now the sum is a measurement and not a hope.

One day of rent is a small price for this answer.

## The card is less than half of the bill

In a plan for such a server with prices from Hong Kong, December 2026, the parts together cost about HK$220,000. The shares are more useful than the prices, which change every month.

| Part | Share |
|---|---:|
| Graphics card, 72 GB | 45% |
| Memory, 128 GB with error correction | 14% |
| Case, cooling, assembly, testing | 10% |
| Backup unit and two offline disks | 8% |
| Processor and mainboard | 7% |
| Protection against power failure | 7% |
| Two disks, mirrored | 6% |
| Two key devices | 5% |

People who plan only the card forget the other half. Keep at least a tenth of the budget free for price changes and for the part that arrives broken.

### Check yourself

1. You halve the context per request. What happens to the number of simultaneous users, and to the time of the last one?
2. A client says “60 users”. Which two questions do you ask before you calculate?
3. Why can a shared prompt cache tell one team something about another?

<details>
<summary>Answers</summary>

1. The context part of the memory is halved, so about twice as many requests fit, and the reading time of the last one is halved too. The writing time stays.
2. How many work with it in the busiest hour, and how often does one of them ask?
3. A prompt whose beginning is already in the cache is answered faster. The time shows that somebody asked about the same document before.

</details>

---

Previous: [When nothing may leave the building](22_private_on_premise.md) · [All chapters](README.md) · Next: [Walls between teams and clients](24_walls_between_teams.md)
