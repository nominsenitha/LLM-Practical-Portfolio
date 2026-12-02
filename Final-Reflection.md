# Final Reflection — PUSL3205 Laboratory Portfolio (Labs 01–06)

**Student ID:** 33795

## Introduction

Completing the six laboratory activities in **PUSL3205 — Large Language Models and Generative AI** helped me connect theory with practical implementation. The labs moved from traditional natural language processing to neural language models, fine-tuning, retrieval-augmented generation (RAG), and a tool-using AI agent. Throughout the portfolio, I learned not only how to build and test AI systems, but also how to recognize their limitations, document evidence, and apply appropriate checks before trusting their outputs.

## Lab 01 — Sentiment Analysis with Traditional Machine Learning

In Lab 01, I worked with 3,000 labelled sentences from Amazon, IMDb and Yelp. I explored the data, cleaned punctuation and whitespace, converted text to lowercase, and represented reviews using Bag-of-Words features. I trained Logistic Regression and Linear SVM models and evaluated them using accuracy, precision, recall and F1-score.

The results were **81.00% accuracy for Logistic Regression** and **81.67% for Linear SVM**, with the SVM slightly ahead on F1-score (0.8220 versus 0.8149). I learned why preprocessing, careful train/test splitting and evaluation metrics matter. I also recognized that Bag-of-Words ignores word order and much of the context needed to interpret complex language.

## Lab 02 — LLMs in Everyday Life: The Busy Student

Lab 02 was different from the coding-focused labs. For **Group 5 — The Busy Student**, our concept was **UniSync AI**, an AI-assisted student productivity app. The proposed design combines deadlines, schedules, task priorities, study sessions and personal time. Its central idea is **adaptive scheduling**: helping students decide what to do next and suggesting changes when plans are disrupted.

This activity showed me how an LLM can support brainstorming, product feature design and writing, while human judgment is needed to evaluate usefulness, feasibility and privacy concerns. The documented outcome is a **conceptual product and low-fidelity wireframe**, not a working application. This distinction is important because a convincing product idea is not the same as a tested product.

## Lab 03 — Building a Tiny Transformer

Lab 03 gave me a more practical understanding of what happens inside a language model. I explored TinyStories, created a character-level vocabulary, constructed next-character prediction sequences, and implemented embeddings, masked multi-head self-attention, feed-forward networks, residual connections and layer normalization in PyTorch.

I monitored training and validation loss, evaluated perplexity and compared a two-layer Transformer with a three-layer version. The three-layer experiment reduced validation loss from **2.3217 to 2.2861**, and perplexity from **10.1933 to 9.8362**. However, generated stories remained mostly incoherent. This was a useful lesson: small improvements in numerical metrics do not necessarily translate into noticeably better text, especially when the model and training budget are limited.

## Lab 04 — Fine-Tuning with LoRA/QLoRA

In Lab 04, I explored how a pre-trained model can be adapted to a specific domain without updating every parameter. I used **SmolLM2-360M-Instruct** with a 30-pair computer-shop question-and-answer dataset, LoRA adapters, 4-bit quantization and supervised fine-tuning. The experiment used an RTX 4050 Laptop GPU with 6 GB of memory and trained approximately **1.19%** of the model's parameters.

I learned that parameter-efficient fine-tuning makes small-model experimentation more practical on constrained hardware. I also encountered training-configuration and parameter-data-type challenges. The fine-tuned model sometimes produced more relevant computer-shop answers, but it also generated repetitive, inaccurate or incomplete responses, including on unseen questions. The small training dataset was a key limitation, and I learned to compare base and fine-tuned models without assuming that fine-tuning always improves quality.

## Lab 05 — Corrective and Evidence-Verified RAG

Lab 05 was one of the most demanding exercises because it combined document processing, retrieval, local language-model inference, evaluation and a user interface. For **Group 3**, the focus was **Corrective and Evidence-Verified RAG** for university information. The project used PDF ingestion, ChromaDB, Ollama, LangChain and Streamlit. I worked with retrieval relevance checking, a bounded retry mechanism, evidence verification, and abstention when the source documents did not justify an answer.

The saved ten-question evaluation reported **10/10 correct answer-versus-abstain decisions**, **3/3 correct abstentions**, and **7/10 verified answers**. The offline test suite also passed **19/19 tests**. I learned that these metrics must be described precisely: matching the expected answer/abstain behavior is not proof that every generated factual statement is correct.

A particularly important challenge was interpreting module tables in PDFs and distinguishing core modules from electives or unsupported prerequisite claims. List-completeness checks and corrective retrieval helped address incomplete answers. The experience reinforced the value of robust document preprocessing, evidence validation, clear limitations and honest abstention.

## Lab 06 — Tool-Using AI Agents and Workflow Automation

Lab 06 connected language-model responses with practical actions. First, I implemented a Python/Ollama multi-tool agent for calculations, date/time, Notepad, file search, file creation and system information. I then added SQLite-based persistent memory and integrated RAG retrieval. These stages demonstrated the difference between generating a text response and selecting a tool that can complete a task.

The later stages extended the project into Google Calendar and **Docker/n8n** workflows. A human-approval step was particularly valuable: a calendar event was created only after approval, while a declined request did not create the event. The final exercise also covered **Google Sheets** student-record retrieval and update, **Google Docs** document creation/content insertion, and an HTML-formatted **Gmail draft**. The email demonstration intentionally created a draft rather than sending a message.

I also gained experience with OAuth configuration, testing workflow nodes, inspecting execution logs, keeping screenshots, sanitizing exported workflow JSON and preparing `.gitignore` rules to avoid committing authentication tokens and local environments. These practices made it clear that successful automation depends as much on safe integration and observability as on the underlying LLM.

## Key Learning Outcomes Across the Portfolio

1. **Progression of methods:** I can now distinguish traditional Bag-of-Words classification, training a small Transformer, adapting a pre-trained model, grounding an LLM with retrieval, and giving an AI agent access to tools.
2. **Evaluation discipline:** Accuracy, F1-score, validation loss, perplexity, behavior accuracy, evidence verification and unit tests measure different aspects of a system. Results need to be interpreted in context.
3. **Data quality matters:** Preprocessing choices, small datasets, PDF extraction issues and retrieval coverage can affect the final answer as much as model selection.
4. **Local development involves trade-offs:** Local Ollama models and GPU-based training provide practical hands-on experience, but depend on memory, compute, model downloads and compatible libraries.
5. **Reliability requires safeguards:** RAG abstention, bounded retries, evidence checks and human approval help reduce unsupported responses and unwanted actions.
6. **Documentation and security are part of engineering:** Clear README files, reproducible setup steps, tests, evidence screenshots, credential exclusion and clean workflow exports are essential to sharing work responsibly.

## Challenges and How I Addressed Them

| Challenge | Approach / lesson |
|---|---|
| Cleaning and representing natural language | Compared original and normalized text, then used BOW features and standard evaluation metrics. |
| Tiny Transformer generated unclear text | Compared training metrics with actual generated samples; documented the model's limitations. |
| Fine-tuning with limited GPU memory | Used LoRA and 4-bit quantization; addressed parameter-type compatibility during training. |
| Incorrect, incomplete or unsupported RAG answers | Added corrective retrieval, evidence verification, abstention checks and targeted unit tests. |
| Connecting tools and Google Workspace services | Used OAuth configuration, node-by-node testing, workflow outputs and human approval. |
| Preparing a public code portfolio | Organized lab folders, screenshots and READMEs; excluded local secrets and replaced selected workflow resource IDs with placeholders. |

## Limitations and Future Improvements

The experiments were carried out for learning purposes, often with small datasets and limited compute. Lab 01 could be extended with TF-IDF and richer linguistic features. Lab 03 would benefit from more training data, longer training and stronger language-model evaluation. Lab 04 requires a larger, better-curated domain dataset and more systematic unseen-question testing. Lab 05 would benefit from additional documents, a larger evaluation set, direct factual-correctness scoring and latency measurements. Lab 06 could be improved with more comprehensive tool permissions, confirmation steps, error handling and automated tests.

The **UniSync AI** idea from Lab 02 could also be advanced from a wireframe into a tested interactive prototype, with careful consideration of calendar privacy, accessibility and student feedback.

## Responsible Use of Generative AI

Generative AI was used to assist with understanding concepts, brainstorming, troubleshooting and organizing documentation. I treated suggested code and answers as material to inspect rather than unquestionable facts. I also learned the importance of keeping user approval in workflows that change external services and protecting private data when publishing code.

Where a result is based on a proposed design, saved experimental output or limited evaluation dataset, this portfolio identifies that scope rather than implying a fully deployed or independently validated system. Any further declaration of generative AI assistance should follow the module's academic integrity requirements.

## Conclusion

Together, Labs 01–06 gave me a broader practical understanding of modern NLP and generative AI. The strongest lesson was that **building a model is only one part of building a useful AI system**. A responsible solution also needs suitable data, testing, grounding, interpretable results, controlled tool access, human oversight and clear documentation. This portfolio represents my learning journey from fundamental sentiment classification to more capable, tool-connected AI workflows, while acknowledging the limitations and improvements still needed.
