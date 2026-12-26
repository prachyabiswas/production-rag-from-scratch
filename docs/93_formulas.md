# 93. Formulas

*Everything that you calculate in these chapters, on one page.*

## Search

| Name | Formula | Remember |
|---|---|---|
| Cosine | $`\cos(a,b)=\dfrac{a\cdot b}{\lVert a\rVert\,\lVert b\rVert}`$ | For vectors of length 1 it is the dot product |
| Distance | $`\lVert a-b\rVert^2=2-2\,(a\cdot b)`$ | Only for vectors of length 1 |
| IDF | $`\ln\!\left(\dfrac{N-n_t+0.5}{n_t+0.5}+1\right)`$ | Rare words count more |
| BM25, one word | $`\text{IDF}\cdot\dfrac{f\,(k_1+1)}{f+k_1\left(1-b+b\,\frac{\lvert D\rvert}{\text{avgdl}}\right)}`$ | $`k_1\approx1.5`$, $`b=0.75`$ |
| RRF | $`\displaystyle\sum_{\text{lists}}\frac{1}{60+\text{rank}}`$ | Missing from a list counts zero |
| MMR | $`\lambda\,\text{sim}(q,d)-(1-\lambda)\max\text{sim}(d,c)`$ | $`\lambda=0.7`$ is a usual start |
| HNSW memory | $`4d+8M`$ bytes per vector | $`d`$ numbers, $`M`$ links |

## Quality

| Name | Formula | Remember |
|---|---|---|
| Correct answers | $`R\,a+(1-R)\,b`$ | Improve $`R`$ first |
| Precision@k | right results in the first $`k`$, divided by $`k`$ | Cannot reach 1 when there are fewer than $`k`$ right ones |
| Recall@k | right results in the first $`k`$, divided by all right ones | For the wide first stage |
| MRR | average of $`1/\text{place of first right result}`$ | No hit counts zero |
| DCG | $`\displaystyle\sum_{\text{right results}}\frac{1}{\log_2(\text{place}+1)}`$ | Divide by the best possible DCG to get nDCG |
| Kappa | $`\dfrac{p_o-p_e}{1-p_e}`$ | 0.7 or more before you trust a judge |
| Coin test | $`2\sum_{i=0}^{l}\binom{n}{i}/2^n`$ | $`l`$ is the smaller count, $`n`$ all changed questions |
| Sample size | $`n\approx16\,p(1-p)/\delta^2`$ | Per version, on different questions |

## Operation

| Name | Formula | Remember |
|---|---|---|
| Tokens for sources | window or limit minus instructions, history, question, answer and margin | Reserve the answer first |
| Cascade time | $`t_1+(1-s_1)\,t_2+(1-s_1)(1-s_2)\,t_3`$ | The average hides the slow cases |
| Cost per question | $`\dfrac{T_{\text{in}}p_{\text{in}}+T_{\text{out}}p_{\text{out}}}{10^6}(1+\text{repairs})+\dfrac{\text{fixed cost}}{\text{questions}}`$ | Fixed cost often dominates |
| Steps of an agent | $`p^{\,n}`$ | $`n`$ decisions, each right with probability $`p`$ |
| Payback | $`\dfrac{\text{project price}}{\text{saving}-\text{running cost}}`$ | Show the bad case too |

## A model on your own card

| Name | Formula | Remember |
|---|---|---|
| Model files | $`P\cdot b/8`$ GB | $`P`$ billion parameters in $`b`$ bits |
| Context, per token | $`2\cdot\text{layers}\cdot\text{heads}_{kv}\cdot\text{head size}\cdot\text{bytes}`$ | Times all tokens of all running requests |
| Last of $`n`$ requests | $`\dfrac{n\cdot\text{prompt}}{\text{read}}+\dfrac{\text{answer}}{\text{write each}}+\text{extra}`$ | Measure both speeds on your card |

## Numbers worth knowing

| Quantity | Rough value |
|---|---|
| One token of English | about 0.75 words, or 4 letters |
| One page of dense text | about 400 tokens in these documents, up to 700 in a law book |
| Vectors that an exact search handles easily | some tens of thousands |
| Candidates for a reranker | 12 to 100 |
| Questions for a first golden set | 50 to 60 |

---

Previous: [RAG from A to Z](92_glossary.md) · [All chapters](README.md) · Next: [Launch checklist](94_launch_checklist.md)
