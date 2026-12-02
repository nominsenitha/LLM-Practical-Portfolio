# PUSL3205 — Large Language Models and Generative AI
## Laboratory Portfolio | Labs 01–06

**Student ID:** 33795  
**Module:** PUSL3205 — Large Language Models and Generative AI

This repository presents my practical work for **PUSL3205 — Large Language Models and Generative AI**, covering six laboratory activities. The portfolio progresses from traditional natural language processing to building, fine-tuning and evaluating language models, applying retrieval-augmented generation (RAG), and developing a local tool-using AI agent integrated with Google Workspace and n8n.

> **Scope:** This is an educational portfolio, not a production-ready AI system. Some demonstrations require locally installed models, API access, OAuth configuration, or GPU hardware. Reported evaluation results come from the individual lab experiments; they should not be interpreted as guarantees of performance in other settings.

## Portfolio at a Glance

| Lab | Topic | Main deliverables |
|---|---|---|
| **01** | Sentiment Analysis Using Traditional Machine Learning | Text cleaning, exploration, Bag-of-Words, Logistic Regression, Linear SVM, evaluation and prediction |
| **02** | AI in Everyday Challenges — Group 5: The Busy Student | **UniSync AI** conceptual student productivity app, proposed features, target users and low-fidelity wireframe |
| **03** | Developing a Tiny Transformer Language Model | TinyStories data exploration, character-level Transformer, training, perplexity, text generation and model checkpoint |
| **04** | Fine-Tuning an LLM Using LoRA/QLoRA | SmolLM2 computer-shop Q&A dataset, 4-bit quantization, LoRA, supervised fine-tuning and comparison with the base model |
| **05** | RAG Architecture — Group 3: Corrective and Evidence-Verified RAG | University document assistant, Streamlit interface, multi-PDF ingestion, ChromaDB, corrective retrieval, verification and evaluation |
| **06** | Building a Tool-Using AI Agent with Ollama | Multi-tool Python agent, persistent memory, RAG integration, Google Calendar, Docker/n8n and Google Workspace workflows |

## Repository Structure

```text
LLM-Practical-Portfolio/
├── README.md                     # This overall portfolio overview
├── Final-Reflection.md          # Overall reflection across Labs 01–06
├── Lab-01-Machine-Learning/
│   ├── README.md
│   ├── notebook/
│   └── screenshots/
├── Lab-02-LLM-Everyday-Life/
│   └── README.md
├── Lab-03-Tiny-Transformer/
│   ├── README.md
│   ├── notebooks/
│   └── results/
├── Lab-04-Fine-Tune/
│   ├── README.md
│   ├── notebooks/
│   └── screenshots/
├── Lab-05-RAG-Pipeline/
│   ├── README.md
│   ├── app.py
│   ├── ingest.py
│   ├── rag_pipeline.py
│   ├── corrective_rag.py
│   ├── evaluation/
│   ├── notebooks/
│   ├── tests/
│   └── screenshots/
└── Lab-06-AI-Agents/
    ├── README.md
    ├── requirements.txt
    ├── Part_A/
    ├── Part_B/
    ├── Part_C/
    ├── Part_D/
    ├── Part_E/workflows/
    └── screenshots/
```

*Each lab has its own README with fuller instructions, implementation notes, results and evidence. The structure above summarizes the intended combined GitHub repository; files and folders excluded by `.gitignore` are not shown.*

## Laboratory Summaries

### Lab 01 — Sentiment Analysis Using Traditional Machine Learning

Using the UCI Sentiment Labelled Sentences dataset, I combined reviews from Amazon, IMDb and Yelp, cleaned the text, explored word frequencies and prepared Bag-of-Words features. I trained **Logistic Regression** and **Linear SVM** models and compared accuracy, precision, recall and F1-score. I also tested unseen example sentences and produced visualizations.

- **Data:** 3,000 valid labelled reviews (1,000 per source); 2 invalid records excluded.
- **Split:** 2,400 training and 600 testing examples.
- **BOW vocabulary:** 4,731 features.
- **Logistic Regression:** 81.00% accuracy; F1-score 0.8149.
- **Linear SVM:** 81.67% accuracy; F1-score 0.8220.

The results show that a relatively simple feature representation and linear classifier can be useful for sentiment classification, while also highlighting the limitations of ignoring word order and context.

**Details:** [Lab 01 README](Lab-01-Machine-Learning/README.md)

### Lab 02 — AI in Everyday Challenges: UniSync AI

For **Group 5 — The Busy Student**, we proposed **UniSync AI**, a conceptual mobile productivity assistant intended to help university students organize academic and personal commitments. Its proposed functions include adaptive scheduling, task prioritization, deadline reminders, assignment breakdown, a focus timer, a group-project planner, and a progress dashboard.

- **Product:** UniSync AI — *Plan smarter. Study better. Live balanced.*
- **Target users:** University students managing lectures, coursework, group projects, employment and personal commitments.
- **Deliverable:** Product concept, feature description, illustrative user scenario and **low-fidelity text wireframe**.
- **LLM role:** Assisting idea development, feature exploration and documentation, with human review of suggestions.

**Important:** This lab documents a **conceptual design**, not a functional mobile application or measured productivity improvement. Any group presentation or additional prototype evidence should be included only if it was actually produced.

**Details:** [Lab 02 README](Lab-02-LLM-Everyday-Life/README.md)

### Lab 03 — Developing a Tiny Transformer Language Model

Using the Hugging Face **TinyStories** dataset, I developed a small **character-level Transformer** in PyTorch. The notebook includes token and position embeddings, causal multi-head self-attention, feed-forward layers, residual connections and layer normalization. I trained the model, monitored training/validation losses, calculated perplexity, generated text and compared two model depths.

| Metric | Original: 2 layers | Experiment: 3 layers |
|---|---:|---:|
| Validation loss | 2.3217 | 2.2861 |
| Perplexity | 10.1933 | 9.8362 |

The three-layer configuration achieved slightly lower validation loss, but **neither model consistently generated coherent stories** in the short experiment. The notebook also documents saving and checking a model checkpoint.

**Details:** [Lab 03 README](Lab-03-Tiny-Transformer/README.md)

### Lab 04 — Fine-Tuning an LLM Using LoRA/QLoRA

I explored parameter-efficient fine-tuning using **HuggingFaceTB/SmolLM2-360M-Instruct** for a computer-shop Q&A domain. The experiment used **30 question-and-answer pairs**, PEFT LoRA adapters, 4-bit NF4 quantization and TRL `SFTTrainer` on an **NVIDIA GeForce RTX 4050 Laptop GPU (6 GB)**.

- **Training/evaluation split:** 27 / 3 examples.
- **Training:** 3 epochs, 21 steps; final reported training loss 2.1961.
- **Trainable parameters:** 4,341,760 (about 1.19% of all parameters).
- **Evaluation:** Compared the original and fine-tuned models on domain-specific and unseen questions.

The fine-tuned model produced useful domain-focused responses for some questions, but also **repetitive, incomplete and inaccurate answers**. Fine-tuning on a tiny dataset did not consistently improve generalization.

**Details:** [Lab 04 README](Lab-04-Fine-Tune/README.md)

### Lab 05 — Corrective and Evidence-Verified RAG

For **Group 3**, I developed a university-knowledge assistant around **Ollama**, **LangChain**, **ChromaDB**, **PyMuPDF** and **Streamlit**. The solution compares baseline RAG with a corrective approach that checks retrieved evidence, refines queries when needed, verifies answers and abstains when the supporting material is insufficient. The Streamlit app supports multiple PDF uploads.

**Saved evaluation evidence:**

| Measure | Corrective RAG result |
|---|---:|
| Answer vs. abstain behavior accuracy | 10/10 (100%) |
| Correct abstentions | 3/3 (100%) |
| Verified answers | 7/10 |
| Corrective retries | 2/10 |
| Local offline unit tests | **19/19 passed** |

**Interpretation:** Behavior accuracy measures whether the system answers or abstains as expected; it is **not** the same as a 100% factual-answer accuracy claim. The evaluation dataset contains only ten questions, so broader validation is needed.

**Details:** [Lab 05 README](Lab-05-RAG-Pipeline/README.md)

### Lab 06 — Building a Tool-Using AI Agent with Ollama

This lab combines Python tool use with local Ollama models and workflow automation:

- **Part A — Multi-tool agent:** Calculator, date/time, Notepad, file search, file creation and system-information tools.
- **Part B — Memory:** SQLite-backed persistent conversation memory.
- **Part C — RAG integration:** Retrieval, memory and calculator use within an agent workflow.
- **Part D — Google Calendar:** OAuth-based calendar reading, availability checking and event creation.
- **Part E — Docker/n8n:** Ollama integration, conversation memory, calendar access and human approval before event creation.
- **Final Exercise — Google Workspace:** Google Sheets student-record update, Google Docs creation/content update, and HTML-formatted **Gmail draft creation (not email sending)**.

The n8n workflow JSON exports included in `Part_E/workflows/` have Google credential references removed and selected resource identifiers replaced with placeholders. New users must configure their **own** credentials and Google resources before running those workflows.

**Details:** [Lab 06 README](Lab-06-AI-Agents/README.md)

## Tools and Technologies

**Core:** Python, Jupyter Notebook, Pandas, NumPy, Scikit-learn, PyTorch, Hugging Face Transformers and Datasets, PEFT, TRL, Bitsandbytes.

**RAG and agents:** Ollama, LangChain, ChromaDB, sentence-transformers, PyMuPDF, Streamlit, SQLite.

**Automation and integrations:** Google Calendar, Sheets, Docs, Drive and Gmail APIs; Google OAuth; Docker; n8n; VS Code; Git/GitHub.

## Reproducibility and Setup

1. Open the specific lab directory and read **its own README** before running the notebook, scripts or workflows.
2. Create an appropriate Python virtual environment and install that lab's dependencies where documented.
3. Download external datasets/models from their official sources where needed. Large model files, virtual environments and generated vector databases may be excluded from Git.
4. For Lab 05, start Ollama and use the documented ingestion procedure to build the local ChromaDB collection from permitted source documents.
5. For Lab 06, configure your own OAuth credentials and import sanitized n8n workflows; never commit credential files or tokens.
6. Review saved outputs and screenshots as **evidence of prior executions**, not a substitute for rerunning tests in a new environment.

No single installation command covers every lab: GPU/CUDA, library versions, local models and third-party credentials differ between experiments.

## Evidence and Assessment Notes

Each laboratory folder contains its own implementation documentation and available evidence (notebook outputs, results, screenshots, tests or workflow exports). The Lab 02 deliverable is a group **product-design concept**, so it should not be assessed as a coding notebook. For Lab 05, the saved results and 19 passing local tests support the documented evaluation, subject to the stated limits. Some experiments may be environment-dependent and are not guaranteed to be reproducible without the same software/hardware setup.

## Privacy, Security and Academic Integrity

- Do not upload `.env` files, OAuth credentials/tokens, private databases, virtual environments or unredacted personal information.
- Do not publish third-party or university source PDFs without permission; if omitted, provide lawful dataset/document setup instructions instead.
- Keep the sanitized n8n JSON exports separate from local backups that may contain credential identifiers.
- Identify the role of generative AI assistance in accordance with module or university rules. The Lab 02 prototype and illustrative schedules should not be presented as a deployed application.
- Results and reflections should describe **observed** outcomes and limitations, not fabricated experiments.

## Overall Reflection

These labs illustrate a progression from **representing language as numerical features** to **learning contextual representations**, **adapting pre-trained language models**, **grounding responses in retrieved evidence**, and finally **connecting an LLM to tools and practical services**. An important recurring lesson is that successful execution does not automatically imply reliable answers: evaluation, verification, human oversight and honest reporting remain essential.

See [Final-Reflection.md](Final-Reflection.md) for the consolidated personal reflection, challenges, outcomes and areas for future improvement.
