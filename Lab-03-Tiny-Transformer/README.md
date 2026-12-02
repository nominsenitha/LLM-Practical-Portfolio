# Lab 03 — Developing a Tiny Transformer Language Model

## 1. Laboratory Session

- **Module:** PUSL3205 – Large Language Models and Generative AI
- **Lab Number:** Lab 03
- **Lab Title:** Developing a Tiny Transformer Language Model
- **Topic:** Dataset Exploration, Character-Level Tokenization, Transformer Architecture, Training, Evaluation, and Text Generation
- **Programming Language:** Python
- **Notebook:** `Lab_03_Tiny_Transformer.ipynb`

---

## 2. Objective

The objective of this laboratory session was to develop and experiment with a small Transformer-based language model using the TinyStories dataset.

The practical covered loading and exploring a text dataset, preparing text for training, implementing character-level tokenization, creating input and target sequences, building a Transformer architecture, training the model, monitoring its learning progress, evaluating it, generating text, experimenting with model settings, and saving the trained model.

The lab provided practical experience with the main components of a language-model training workflow and showed how model configuration can affect performance and generated text.

---

## 3. Tasks and Implementation

### Task 1 — Load and Explore the Dataset

The TinyStories dataset was loaded using the Hugging Face `datasets` library.

The training split contained **2,119,719 stories**. A small selection of stories was explored to inspect the text and understand the dataset structure.

Story lengths were also examined using the first 10,000 stories.

**Story length statistics:**

| Statistic | Result |
|---|---:|
| Average length | 169.0708 words |
| Minimum length | 43 words |
| Maximum length | 878 words |
| Median length | 151 words |

A histogram was created to visualise the distribution of story lengths.

**Evidence:** `results/01_Load_Dataset.png`, `results/02_Explore_Dataset.png`, `results/03_Text_Length_Statistics.png`, `results/04_Length_Histogram.png`

---

### Task 2 — Text Preprocessing and Character-Level Tokenization

A subset of stories was selected for preprocessing. Character-level tokenization was used instead of word-level tokenization.

The vocabulary was created from the unique characters in the selected text. Each character was assigned an integer index, allowing the text to be represented numerically.

The vocabulary contained **90 unique characters**.

The text was encoded into integer sequences and decoded again to verify that the encoding and decoding process worked correctly.

**Main results:**

| Item | Result |
|---|---:|
| Selected stories | 5,000 |
| Vocabulary size | 90 characters |
| Encoding/decoding verification | Successful |

**Evidence:** `results/05_Select_Stories.png`, `results/06_Character_Tokenization.png`, `results/07_Text_Encoding.png`, `results/08_Decode_Verification.png`

---

### Task 3 — Prepare Training Data

The encoded text was prepared for language-model training using a fixed context length.

The model used a **block size of 128**. Input sequences and target sequences were created by shifting the encoded text by one character. This setup trains the model to predict the next character based on the previous characters.

Batches were generated for training, and their shapes and input-target alignment were checked.

| Setting | Value |
|---|---:|
| Block size | 128 |
| Batch size | 32 |
| Input sequence shape | `(32, 128)` |
| Target sequence shape | `(32, 128)` |

**Evidence:** `results/09_Input_Target_Sequences.png`, `results/10_Sequence_Alignment.png`, `results/11_Batch_Verification.png`

---

### Task 4 — Build the Transformer Architecture

A small Transformer language model was implemented using PyTorch.

The architecture included the following components:

1. **Token embeddings** — converted character IDs into embedding vectors.
2. **Positional embeddings** — added position information to token embeddings.
3. **Causal masking** — prevented the model from attending to future characters during next-character prediction.
4. **Multi-head self-attention** — allowed the model to learn relationships between characters within the context.
5. **Feed-forward network (FFN)** — processed the attention representations.
6. **Transformer block** — combined attention, feed-forward layers, residual connections, and layer normalisation.
7. **TinyTransformer model** — combined the components and produced logits for next-character prediction.

The original model configuration used an embedding dimension of 64, four attention heads, and two Transformer layers.

| Setting | Value |
|---|---:|
| Vocabulary size | 90 |
| Embedding dimension | 64 |
| Context / block size | 128 |
| Attention heads | 4 |
| Transformer layers | 2 (original model) |

Component tests were performed to verify the attention module, feed-forward network, Transformer block, and complete model.

**Evidence:** `results/12_Attention_Test.png`, `results/13_FFN_Test.png`, `results/14_Transformer_Block_Test.png`, `results/15_Tiny_Transformer_Test.png`

---

### Task 5 — Initialize the Model and Training Components

The original TinyTransformer model was initialized with the selected architecture settings.

The training components included:

- **Loss function:** Cross-Entropy Loss
- **Optimizer:** AdamW
- **Learning rate:** 0.001

The model was prepared to train on the available CUDA GPU when supported.

---

### Task 6 — Train the Model

A training subset of 300,000 characters was used for the training experiment. The data was split into training and validation sets.

| Dataset | Characters |
|---|---:|
| Training set (90%) | 270,000 |
| Validation set (10%) | 30,000 |
| Total | 300,000 |

The original two-layer model was trained for **300 steps**. Training and validation loss were monitored at intervals during training.

The loss decreased during training, indicating that the model learned patterns from the text.

**Evidence:** `results/16_Initial_Loss.png`, `results/17_Training_Progress.png`

---

### Task 7 — Monitor Training

Training and validation loss were plotted to observe the learning process.

The loss curves showed a decrease in loss during training. The curves were used to monitor the model's learning progress and check for signs of overfitting.

**Evidence:** `results/18_Training_Loss_Graph.png`

---

### Task 8 — Evaluate the Model

The trained original model was evaluated using training and validation data.

| Metric | Result |
|---|---:|
| Final training loss | 2.3010 |
| Final validation loss | 2.3217 |
| Perplexity | 10.1933 |

Perplexity was calculated from the validation loss and was used as an additional measure of language-model performance.

**Evidence:** `results/19_Model_Evaluation.png`

---

### Task 9 — Generate Stories

The trained model was used to generate text from the prompt **“Once upon a time”**.

The model generated character sequences, but the output was mostly incoherent and contained broken words and sentence structure. This showed that the small model and limited training setup had learned some text patterns but had not learned to generate consistently meaningful stories.

**Evidence:** `results/20_Generated_Story.png`

---

### Task 10 — Experiment with Model Settings

An experiment was performed by increasing the number of Transformer layers from **2 to 3**.

The original model was kept unchanged. A separate experimental model and optimizer were created, and the experiment was trained using the same general training setup for comparison.

#### 10.1 Model Configuration

| Setting | Original Model | Experimental Model |
|---|---:|---:|
| Transformer layers | 2 | 3 |
| Attention heads | 4 | 4 |
| Embedding dimension | 64 | 64 |
| Block size | 128 | 128 |
| Training steps | 300 | 300 |

#### 10.2 Performance Comparison

| Metric | Original (2 layers) | Experiment (3 layers) |
|---|---:|---:|
| Training loss | 2.3010 | 2.2863 |
| Validation loss | 2.3217 | 2.2861 |
| Perplexity | 10.1933 | 9.8362 |

The experimental model achieved slightly lower training loss, validation loss, and perplexity.

#### 10.3 Generated Text Comparison

Both models were tested using the same prompt, **“Once upon a time”**, with the same generation settings.

Although the experimental model showed slightly better numerical results, both models generated mostly incoherent text. Increasing the number of layers did not produce a clear improvement in story quality.

**Evidence:** `results/21_Experiment_Performance.png`, `results/22_Text_Comparison.png`, `results/23_Loss_Comparison_Graph.png`, `results/24_Final_Observation.png`

---

### Task 11 — Save the Trained Model

The original two-layer model was saved as a checkpoint.

The checkpoint included the model state dictionary and configuration information needed to reconstruct the model, including vocabulary size, embedding dimension, block size, number of attention heads, number of layers, and character-to-index and index-to-character mappings.

The saved file was verified, and the checkpoint was loaded to inspect its stored keys and configuration.

| Item | Result |
|---|---|
| Saved model file | `saved_model/tiny_transformer.pth` |
| Model file size | Approximately 485.18 KB |
| Checkpoint verification | Successful |
| Model configuration inspection | Successful |

**Evidence:** `results/25_Saved_Model_Verification.png`, `results/26_Checkpoint_Verification.png`

---

## 4. Results and Evidence

The practical implemented a complete small-scale Transformer language-model workflow.

The main results were:

- Loaded and explored the TinyStories dataset.
- Selected a subset of stories and performed character-level tokenization.
- Created a vocabulary of 90 characters.
- Encoded and decoded text successfully.
- Prepared next-character input and target sequences.
- Implemented a Transformer model with embeddings, causal attention, feed-forward layers, residual connections, and layer normalisation.
- Trained the original two-layer model for 300 steps.
- Monitored training and validation loss.
- Evaluated the model and calculated perplexity.
- Generated text from a prompt.
- Compared a two-layer model with a three-layer experimental model.
- Saved and verified the original trained model checkpoint.

The numerical results showed a small improvement when the model depth was increased from two layers to three layers. However, the generated text from both models remained mostly incoherent.

---

## 5. Observations

Character-level tokenization represented text using individual characters instead of whole words. This produced a relatively small vocabulary, but the model needed to learn character sequences to form words and sentences.

The input and target sequences were shifted by one character so that the model learned next-character prediction. Causal masking was important because the model should not use future characters when predicting the next character.

The training and validation losses decreased during training. The final validation loss was slightly higher than the training loss for the original model, but the results did not show significant overfitting during the short training run.

The original model generated mostly incoherent text. This was expected to be a limitation of the small model, limited training steps, and small training subset used in the practical.

Increasing the Transformer depth from two layers to three layers produced slightly lower loss and perplexity. However, this numerical improvement did not translate into a clear improvement in generated story quality.

Overall, the experiment demonstrated that changing model architecture can affect performance metrics, but a small improvement in loss does not necessarily mean that generated text becomes noticeably better.

---

## 6. Learning Outcomes

After completing this laboratory session, I gained practical experience in:

- Loading and exploring a text dataset using the Hugging Face `datasets` library.
- Inspecting story samples and analysing text lengths.
- Performing character-level tokenization.
- Creating a character vocabulary and encoding/decoding text.
- Preparing input and target sequences for next-character prediction.
- Understanding token embeddings and positional embeddings.
- Implementing causal masking.
- Implementing multi-head self-attention.
- Building feed-forward networks and Transformer blocks.
- Constructing a small Transformer language model using PyTorch.
- Initializing a loss function and optimizer.
- Training a model and monitoring training and validation loss.
- Evaluating a language model using loss and perplexity.
- Generating text from a trained model.
- Experimenting with model architecture settings.
- Comparing model performance and generated text.
- Saving and loading a model checkpoint.

This laboratory provided practical understanding of the main stages involved in developing and experimenting with a small Transformer language model.

---

## 7. Tools and Libraries

The practical was implemented using Python and the following tools and libraries:

| Tool / Library | Purpose |
|---|---|
| Python | Main programming language |
| PyTorch | Transformer implementation, training, and model evaluation |
| Hugging Face `datasets` | Loading the TinyStories dataset |
| NumPy | Numerical operations |
| Matplotlib | Plotting training and validation loss |
| Jupyter Notebook | Interactive implementation and experimentation |
| CUDA | GPU acceleration when available |

---

## 8. Project Structure

The laboratory folder is organised as follows:

```text
Lab-03-Tiny-Transformer/
│
├── notebooks/
│   ├── saved_model/
│   └── Lab_03_Tiny_Transformer.ipynb
│
├── results/
│   ├── 01_Load_Dataset.png
│   ├── 02_Explore_Dataset.png
│   ├── 03_Text_Length_Statistics.png
│   ├── 04_Length_Histogram.png
│   ├── 05_Select_Stories.png
│   ├── 06_Character_Tokenization.png
│   ├── 07_Text_Encoding.png
│   ├── 08_Decode_Verification.png
│   ├── 09_Input_Target_Sequences.png
│   ├── 10_Sequence_Alignment.png
│   ├── 11_Batch_Verification.png
│   ├── 12_Attention_Test.png
│   ├── 13_FFN_Test.png
│   ├── 14_Transformer_Block_Test.png
│   ├── 15_Tiny_Transformer_Test.png
│   ├── 16_Initial_Loss.png
│   ├── 17_Training_Progress.png
│   ├── 18_Training_Loss_Graph.png
│   ├── 19_Model_Evaluation.png
│   ├── 20_Generated_Story.png
│   ├── 21_Experiment_Performance.png
│   ├── 22_Text_Comparison.png
│   ├── 23_Loss_Comparison_Graph.png
│   ├── 24_Final_Observation.png
│   ├── 25_Saved_Model_Verification.png
│   └── 26_Checkpoint_Verification.png
│
└── README.md
```


---

## 9. Dataset Source

**Dataset:** TinyStories

TinyStories was used as the text dataset for training the small Transformer language model.

The dataset was loaded using the Hugging Face `datasets` library. The practical used selected subsets of the dataset for preprocessing and model training.

Dataset information:

- Hugging Face dataset: `TinyStories`
- Training split size reported during exploration: 2,119,719 stories

---

## 10. Generative AI Assistance

Generative AI was used as an assistance tool during the practical for technical guidance, explaining Transformer and language-model concepts, debugging code, supporting implementation, and helping organise the laboratory documentation.

The notebook code was executed, outputs were inspected, and model results were evaluated as part of the practical workflow.

The use of Generative AI will be declared according to the module's required GenAI declaration process.
