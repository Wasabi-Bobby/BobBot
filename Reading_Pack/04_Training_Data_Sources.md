# 04: Where Training Data Comes From

> **Reality check:** for a 10–100 user coding assistant you'll most likely *use* an already-trained open model. You'd only need data for (a) a LoRA fine-tune or (b) learning and experiments. Still, knowing what went into your base model matters for licensing and security.

## 1. Pretraining corpora (open)

| Dataset | Approx. size | Licence | Notes |
|---|---|---|---|
| **Common Crawl** | Petabytes (raw) | CC terms of use; underlying content has its own copyright | The raw source almost everyone filters. https://commoncrawl.org |
| **FineWeb** (Hugging Face) | ~15T tokens (English) | ODC-BY | Carefully deduplicated and filtered Common Crawl. https://huggingface.co/datasets/HuggingFaceFW/fineweb |
| **FineWeb-Edu** | ~1.3T tokens | ODC-BY | Filtered by an "educational quality" classifier; high quality per token. https://huggingface.co/datasets/HuggingFaceFW/fineweb-edu |
| **FineWeb 2** | Multilingual, 1000+ languages | ODC-BY | https://huggingface.co/datasets/HuggingFaceFW/fineweb-2 |
| **DCLM-Baseline** | ~4T tokens | CC-BY-4.0 | From the DataComp-LM benchmark; model-based filtering. https://huggingface.co/datasets/mlfoundations/dclm-baseline-1.0 |
| **Dolma** (AI2) | Several trillion tokens | ODC-BY | Used for OLMo models; fully documented. https://huggingface.co/datasets/allenai/dolma |
| **Nemotron-CC** (NVIDIA) | ~6.3T tokens | NVIDIA data licence | Includes synthetic rephrasings of web text. https://arxiv.org/abs/2412.02595 |
| **Common Pile v0.1** (EleutherAI et al.) | ~8 TB of text | **Only openly licensed / public domain** | The main "clean licence" corpus (2025). https://huggingface.co/common-pile · paper: https://arxiv.org/abs/2506.05209 |
| **RedPajama-V2** | ~30T tokens (raw + quality signals) | Mixed | Raw material with quality annotations. |
| **The Pile** | 825 GB | Mixed (some contested, e.g. Books3) | Historic; avoid the contested parts. |

## 2. Code data

| Dataset | Notes |
|---|---|
| **The Stack v2** (BigCode / Software Heritage) | ~600 programming languages, permissively licensed repos, opt-out honoured. https://huggingface.co/datasets/bigcode/the-stack-v2 |
| **Software Heritage archive** | The source behind Stack v2. https://www.softwareheritage.org |
| **StarCoder2 data / OpenCoder data** | Code pretraining mixes with documented recipes. https://huggingface.co/bigcode |
| **GitHub issues, PRs, commits** (in Stack v2 extras) | Important for "agentic" skills (bug → fix). |
| **Your own repos** | The most valuable data for *your* assistant. Usually used via retrieval, not training. |

## 3. Post-training data (SFT, preference, RL)

| Dataset | What it's for |
|---|---|
| **Tülu 3 SFT mixture / preference data** (AI2) | General instruction following, fully open. https://huggingface.co/datasets/allenai/tulu-3-sft-mixture |
| **OpenCodeReasoning / OpenCodeInstruct** (NVIDIA) | Code reasoning traces. https://huggingface.co/nvidia |
| **SWE-Gym / SWE-smith / SWE-bench-extra** | Executable repo environments for training coding agents with RL. https://github.com/SWE-bench/SWE-smith |
| **Magicoder OSS-Instruct, Evol-Instruct-Code** | Synthetic code instructions |
| **Hugging Face SmolTalk / smol datasets** | Small-model SFT data. https://huggingface.co/HuggingFaceTB |
| **Your logs** (consented, scrubbed) | Accepted vs. rejected suggestions, corrected agent trajectories. The best fine-tuning data you'll ever get. |

## 4. Licensing and legal (important)

- "Publicly available" ≠ "licensed for training." Several lawsuits over training on copyrighted books, news and code ran through 2023–2026, with mixed outcomes. **Get legal advice before training on, or distributing models trained on, anything that isn't clearly licensed.**
- Check each dataset's **licence and its terms of use**. Many synthetic datasets inherit restrictions from the model that generated them; some model licences forbid using outputs to train competing models.
- **Open-weight model licences differ a lot.** Apache-2.0/MIT (e.g. some Qwen, DeepSeek, Mistral and Xiaomi releases) vs. custom licences with user-count caps, attribution requirements or use restrictions. Read the licence for every model you deploy.
- **EU AI Act:** obligations for general-purpose model *providers* (training-data summaries, copyright policy) have applied since Aug 2025 and were *not* delayed by the 2026 Digital Omnibus (in force 27 Jul 2026). High-risk system obligations moved to Dec 2027 / Aug 2028. If you only *deploy* an existing model internally for coding, your obligations are much lighter, but check with counsel if you have EU users.
- **PII and secrets:** scrub API keys, credentials, emails and customer data from anything you train on. Tools: `trufflehog`, `gitleaks`, Microsoft Presidio.

## 5. Read these

- FineWeb paper / blog ("decanting the web"): https://huggingface.co/spaces/HuggingFaceFW/blogpost-fineweb-v1
- The Common Pile paper: https://arxiv.org/abs/2506.05209
- The Stack v2 / StarCoder2 paper: https://arxiv.org/abs/2402.19173
- Data Provenance Initiative (audits of dataset licences): https://www.dataprovenance.org
- DataComp-LM (DCLM): https://arxiv.org/abs/2406.11794
- Hugging Face datasets hub (search, filter by licence): https://huggingface.co/datasets
- EU AI Act Digital Omnibus summary (Mondaq): https://www.mondaq.com/eu-digital-omnibus-on-ai-enters-into-force/1825722
