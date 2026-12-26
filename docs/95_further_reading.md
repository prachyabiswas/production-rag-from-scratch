# 95. Further reading

*The papers and pages behind these chapters, in the order in which they are useful. One line each says why.*

## Start with these five

1. **The paper that gave RAG its name** ([Lewis and others, 2020](https://arxiv.org/abs/2005.11401)). Read the introduction and the figure. The formula of [chapter 3](03_rag_from_first_principles.md) comes from here.
2. **What commercial legal tools get wrong** ([Magesh and others, 2025](https://arxiv.org/abs/2405.20362)). The best argument for a citation checker, with numbers.
3. **Why the middle of a long prompt is read badly** ([Liu and others, 2023](https://arxiv.org/abs/2307.03172)). Changes how you fill a context.
4. **Contextual retrieval** ([Anthropic, 2024](https://www.anthropic.com/engineering/contextual-retrieval)). A practical article about chunks that carry their own context.
5. **How trustworthy is a model as a judge?** ([Zheng and others, 2023](https://arxiv.org/abs/2306.05685)) Read it before you believe a score.

## Search

- BM25 from the people who made it ([Robertson and Zaragoza, 2009](https://doi.org/10.1561/1500000019))
- Sentence embeddings with two towers ([Reimers and Gurevych, 2019](https://arxiv.org/abs/1908.10084))
- The layered graph behind most vector indexes ([Malkov and Yashunin, 2016](https://arxiv.org/abs/1603.09320))
- Reciprocal rank fusion, two pages that are still used everywhere ([Cormack and others, 2009](https://doi.org/10.1145/1571941.1572114))
- Searching with an invented answer, HyDE ([Gao and others, 2022](https://arxiv.org/abs/2212.10496))
- Checking the found passages and searching again, corrective RAG ([Yan and others, 2024](https://arxiv.org/abs/2401.15884))
- Search over a graph of entities ([Edge and others, 2024](https://arxiv.org/abs/2404.16130))
- A public test set for legal search ([Pipitone and Alami, 2024](https://arxiv.org/abs/2408.10343))

## Trust

- Orders that hide in documents ([Greshake and others, 2023](https://arxiv.org/abs/2302.12173))
- Why prompt injection is not like SQL injection ([UK National Cyber Security Centre](https://www.ncsc.gov.uk/blog-post/prompt-injection-is-not-sql-injection))
- The ten main risks, 2026 edition ([OWASP, 2026](https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/))
- Finding names and numbers with labels that you choose yourself ([Zaratiana and others, 2023](https://arxiv.org/abs/2311.08526))
- A model that recognises harmful content ([Inan and others, 2023](https://arxiv.org/abs/2312.06674))
- Scores for RAG with a model as judge ([Es and others, 2023](https://arxiv.org/abs/2309.15217))

## Private systems

- When may a destroyed key count as erased data? ([NIST, questions and answers on SP 800-88r2](https://csrc.nist.gov/files/pubs/sp/800/88/r2/final/docs/sp800-88r2-faq.pdf))
- Documentation of a program that serves models on your own card ([vLLM documentation](https://docs.vllm.ai/))
- How its prompt cache can be separated between users ([vLLM documentation, prefix caching](https://docs.vllm.ai/en/latest/design/prefix_caching/))

## Practise with

- [private-legal-ai-hk](https://github.com/prachyabiswas/private-legal-ai-hk): Project B as a prototype, with a data set of real Hong Kong statutes and 176 test questions
- [Agentic-AI-From-Scratch](https://github.com/prachyabiswas/Agentic-AI-From-Scratch): the step before this repository, from “what is generative AI” to a first RAG with LangChain

---

Previous: [Launch checklist](94_launch_checklist.md) · [All chapters](README.md)
