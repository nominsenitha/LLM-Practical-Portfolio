# Lab 04 — Fine-Tuning an LLM using LoRA/QLoRA

## 1. Laboratory Session

- **Module:** PUSL3205 – Large Language Models and Generative AI
- **Lab Number:** Lab 04
- **Lab Title:** Fine-Tuning an LLM using LoRA/QLoRA
- **Topic:** Large Language Model Fine-Tuning, PEFT, LoRA/QLoRA, Supervised Fine-Tuning, and Model Evaluation
- **Programming Language:** Python
- **Notebook:** `Lab_04_Fine_Tune.ipynb`

---

## 2. Objective

The objective of this laboratory session was to fine-tune a small instruction-tuned language model using LoRA or QLoRA for a specific domain.

The practical covered installing the required libraries, checking GPU resources, selecting a suitable language model, preparing a domain-specific question-and-answer dataset, configuring LoRA and 4-bit quantization, fine-tuning the model using supervised training, comparing the original and fine-tuned models, and testing model performance on unseen questions.

The lab provided practical experience with parameter-efficient fine-tuning and demonstrated how fine-tuning can affect the performance of a language model on domain-specific tasks.

---

## 3. Tasks and Implementation

### Task 1 — Install Required Libraries

The required libraries were installed and verified for the fine-tuning workflow.

The main libraries included:

- Transformers
- Datasets
- PEFT
- TRL
- Accelerate
- Bitsandbytes

The installed library versions were verified by importing the libraries and checking their version numbers.

---

### Task 2 — Check GPU Availability and Resources

GPU availability was checked using PyTorch.

The available hardware was:

| Item | Result |
|---|---|
| PyTorch Version | 2.14.1+cu130 |
| CUDA Available | True |
| GPU | NVIDIA GeForce RTX 4050 Laptop GPU |
| CUDA Version | 13.0 |
| GPU Memory | 6.00 GB |

GPU acceleration was used to make model loading and fine-tuning more practical. GPU memory was also considered when selecting the model and configuring quantization.

---

### Task 3 — Select an Instruction-Tuned Model

Two small instruction-tuned causal language models were investigated:

| Model | Parameters |
|---|---:|
| Qwen2.5-0.5B-Instruct | 0.5 Billion |
| SmolLM2-360M-Instruct | 360 Million |

The selected model was:

**HuggingFaceTB/SmolLM2-360M-Instruct**

The model was selected because of its smaller size and lower GPU memory requirements, making it more suitable for fine-tuning using the available 6 GB GPU memory.

The tokenizer was loaded successfully.

| Item | Result |
|---|---|
| Selected Model | SmolLM2-360M-Instruct |
| Model ID | `HuggingFaceTB/SmolLM2-360M-Instruct` |
| Vocabulary Size | 49,152 |
| Tokenizer Loading | Successful |

---

### Task 4 — Prepare the Domain-Specific Dataset

A computer shop question-and-answer dataset was created for fine-tuning.

The dataset contained **30 question-and-answer pairs** covering computer hardware, components, accessories, purchasing advice, and basic troubleshooting.

The dataset was converted into Hugging Face Dataset format with the following columns:

- `question`
- `answer`

The examples were then formatted using the model's chat template to prepare them for supervised fine-tuning.

| Item | Result |
|---|---|
| Domain | Computer Shop |
| Number of QA pairs | 30 |
| Dataset Format | Hugging Face Dataset |
| Original Columns | `question`, `answer` |
| Formatted Column | `text` |
| Dataset Formatting | Successful |

---

### Task 5 — Configure LoRA and QLoRA

LoRA was configured using the PEFT library.

The configuration included a rank of 8, LoRA alpha of 16, dropout of 0.05, and selected projection and feed-forward modules as target modules.

Four-bit quantization was also configured using Bitsandbytes with the NF4 quantization type and double quantization.

| Setting | Value |
|---|---|
| LoRA Rank (`r`) | 8 |
| LoRA Alpha | 16 |
| LoRA Dropout | 0.05 |
| Quantization | 4-bit |
| Quantization Type | NF4 |
| Double Quantization | Enabled |
| Compute Data Type | Float16 |

The quantized model was loaded successfully on the CUDA GPU.

LoRA adapters were applied to the model, reducing the number of parameters that required training.

| Parameter | Result |
|---|---:|
| Trainable Parameters | 4,341,760 |
| Total Parameters | 366,162,880 |
| Trainable Percentage | 1.1857% |

---

### Task 6 — Fine-Tune the Model

The formatted dataset was divided into training and evaluation datasets.

| Dataset | Samples |
|---|---:|
| Training Set | 27 |
| Evaluation Set | 3 |
| Total | 30 |

The model was fine-tuned using Hugging Face TRL's `SFTTrainer`.

The training configuration used three epochs, a learning rate of 0.0002, a per-device batch size of 1, and gradient accumulation steps of 4.

During the initial training attempt, a parameter data type compatibility issue occurred. The trainable LoRA parameters were converted to float32, and the SFTTrainer was recreated before the successful training run.

The fine-tuning process was completed successfully.

#### Training Configuration

| Setting | Value |
|---|---:|
| Training Epochs | 3 |
| Training Batch Size | 1 |
| Evaluation Batch Size | 1 |
| Gradient Accumulation Steps | 4 |
| Learning Rate | 0.0002 |
| Evaluation Strategy | Every Epoch |
| Activation Checkpointing | Enabled |

#### Training Results

| Epoch | Training Loss | Validation Loss |
|---|---:|---:|
| 1 | 2.3101 | 2.5353 |
| 2 | 1.6821 | 2.0768 |
| 3 | 1.7960 | 1.9219 |

| Metric | Result |
|---|---:|
| Final Training Loss | 2.1961 |
| Training Time | 62.32 seconds |
| Training Steps | 21 |
| Completed Epochs | 3 |

The validation loss decreased across the three epochs, indicating improvement on the evaluation dataset during training.

---

### Task 7 — Compare the Original and Fine-Tuned Models

The original SmolLM2-360M-Instruct model and the fine-tuned model were tested using the same eight computer shop-related questions.

The comparison covered topics such as:

- CPU
- RAM and storage
- SSD benefits
- Laptop purchasing advice
- Slow computer troubleshooting
- Computer power problems
- Virus protection
- RAM upgrades

The results showed that the fine-tuned model produced more domain-focused responses for some questions. However, some responses were repetitive, incomplete, or contained factual errors.

The fine-tuned model did not consistently provide better answers than the original model.

---

### Task 8 — Test Unseen Questions

New computer shop-related questions that were not included in the training dataset were prepared to evaluate the model's generalization ability.

The unseen questions covered:

- Intel Core i5 and i7 processors
- Laptop battery drain
- Thermal paste
- External monitors
- USB 2.0 and USB 3.0
- Wi-Fi connection problems
- Dual-channel RAM
- Laptop gaming performance

The original and fine-tuned models were evaluated using the unseen questions.

The fine-tuned model produced reasonable responses for some questions, such as thermal paste and external monitors. However, it also produced inaccurate information, repetitive responses, and incomplete answers for several questions.

The results demonstrated that fine-tuning did not consistently improve performance on unseen questions.

---

## 4. Results and Evidence

The laboratory implemented a complete parameter-efficient fine-tuning workflow using a small instruction-tuned language model.

The main results were:

- Installed and verified the required libraries.
- Identified the available NVIDIA RTX 4050 GPU and its 6 GB memory.
- Selected SmolLM2-360M-Instruct for fine-tuning.
- Created a computer shop dataset containing 30 QA pairs.
- Formatted the dataset using the model's chat template.
- Configured LoRA and 4-bit quantization.
- Applied LoRA adapters to the model.
- Reduced the trainable parameters to approximately 1.19% of the total parameters.
- Fine-tuned the model successfully for three epochs.
- Evaluated training and validation loss.
- Compared original and fine-tuned model responses.
- Tested the model using unseen computer shop-related questions.

Although the fine-tuned model improved some domain-specific responses, its overall response quality was inconsistent.

---

## 5. Observations

LoRA and 4-bit quantization made fine-tuning a small instruction-tuned model more practical using the available GPU memory.

Only a small percentage of the model parameters were trainable during fine-tuning. This demonstrated the benefit of parameter-efficient fine-tuning compared with training all model parameters.

The validation loss decreased across the training epochs, showing that the model improved on the evaluation dataset.

However, the fine-tuned model sometimes generated repetitive answers, inaccurate information, and incomplete responses. These problems were also observed during testing with unseen questions.

The experiment demonstrated that fine-tuning can improve responses for some domain-specific questions, but it does not guarantee improved accuracy or generalization for every question.

The small dataset of 30 QA pairs was a limitation of the experiment. A larger and more diverse dataset, improved training examples, and further evaluation could help improve the model's performance.

---

## 6. Learning Outcomes

After completing this laboratory session, I gained practical experience in:

- Installing and verifying libraries for LLM fine-tuning.
- Checking GPU availability and memory resources.
- Selecting a small instruction-tuned language model.
- Preparing a domain-specific question-and-answer dataset.
- Converting data into Hugging Face Dataset format.
- Formatting data using a model chat template.
- Configuring LoRA using the PEFT library.
- Applying 4-bit quantization using Bitsandbytes.
- Preparing a quantized model for fine-tuning.
- Applying LoRA adapters to a language model.
- Configuring supervised fine-tuning using TRL.
- Training a language model using SFTTrainer.
- Handling parameter data type compatibility issues.
- Monitoring training and validation loss.
- Comparing original and fine-tuned language models.
- Testing model performance using unseen questions.
- Evaluating the limitations of fine-tuning and generalization.

This laboratory provided practical understanding of parameter-efficient fine-tuning and the evaluation of language models using domain-specific and unseen questions.

---

## 7. Tools and Libraries

The practical was implemented using Python and the following tools and libraries:

| Tool / Library | Purpose |
|---|---|
| Python | Main programming language |
| PyTorch | Model loading, GPU support, and training |
| Transformers | Loading the pre-trained language model and tokenizer |
| Hugging Face Datasets | Preparing the QA dataset |
| PEFT | Configuring and applying LoRA |
| TRL | Supervised fine-tuning using SFTTrainer |
| Accelerate | Model and training support |
| Bitsandbytes | 4-bit quantization |
| Jupyter Notebook | Interactive implementation and experimentation |
| CUDA | GPU acceleration |

---

## 8. Project Structure

The laboratory folder is organised as follows:

```text
Lab-04-Fine-Tune/
│
├── notebooks/
│   ├── Lab_04_Fine_Tune.ipynb
│   └── smollm2-computer-shop/
│
├── screenshots/
│   ├── 01_Library_Verification.png
│   ├── 02_GPU_Check.png
│   ├── 03_Model_Selection.png
│   ├── 04_QA_Dataset.png
│   ├── 05_Formatted_Dataset.png
│   ├── 06_LoRA_Config.png
│   ├── 07_4Bit_Quantization.png
│   ├── 08_Trainable_Parameters.png
│   ├── 09_Dataset_Split.png
│   ├── 10_Dtype_Fix.png
│   ├── 11_Successful_Training.png
│   ├── 12_Training_Results.png
│   ├── 13_Model_Comparison.png
│   └── 14_Unseen_Testing.png
│
├── Lab sheet 4.pdf
└── README.md
```

---

## 9. Model Source

**Model:** SmolLM2-360M-Instruct

**Hugging Face Model ID:** `HuggingFaceTB/SmolLM2-360M-Instruct`

The model was downloaded and loaded using the Hugging Face Transformers library. It was selected because its smaller size made it more suitable for the available GPU resources.

---

## 10. Generative AI Assistance

Generative AI was used as an assistance tool during the practical for technical guidance, explaining fine-tuning concepts, debugging code, supporting implementation, and helping organise laboratory documentation.

The notebook code was executed, outputs were inspected, and model results were evaluated as part of the practical workflow.

The use of Generative AI will be declared according to the module's required GenAI declaration process.