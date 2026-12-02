# Lab 01 — Sentiment Analysis Using Traditional Machine Learning

## 1. Laboratory Session

- **Module:** PUSL3205 – Large Language Models and Generative AI
- **Lab Number:** Lab 01
- **Lab Title:** Sentiment Analysis Using Traditional Machine Learning
- **Topic:** Text Preprocessing, Bag-of-Words (BOW), and Machine Learning
- **Programming Language:** Python
- **Notebook:** `notebook/Lab_01_Sentiment_Analysis.ipynb`

---

## 2. Objective

The objective of this laboratory session was to practise basic Natural Language Processing (NLP) tasks by developing a sentiment analysis system using traditional machine learning techniques.

The practical involved downloading and loading a text dataset, preprocessing text data, exploring positive and negative reviews, converting text into numerical features using the Bag-of-Words (BOW) technique, training machine learning models, evaluating their performance, and testing the trained models using new sentences.

---

## 3. Tasks and Implementation

### Task 1 — Download and Load the Dataset

The UCI Sentiment Labelled Sentences dataset was downloaded and loaded using Python. The dataset contains reviews from three sources:

- Amazon
- IMDb
- Yelp

The three datasets were combined into a single Pandas DataFrame. Records without valid sentiment labels were excluded during loading.

The sentiment labels were:

- `0` – Negative
- `1` – Positive

**Implementation:**
- Downloaded the dataset ZIP file.
- Loaded the Amazon, IMDb, and Yelp text files.
- Extracted review text and sentiment labels.
- Excluded invalid records.
- Combined all valid records into a single DataFrame.
- Displayed dataset information and the first five records.

**Results:**

| Dataset Source | Records |
|---|---:|
| Amazon | 1,000 |
| IMDb | 1,000 |
| Yelp | 1,000 |
| **Total valid records** | **3,000** |

Two invalid records from the IMDb dataset were excluded.

The final dataset contained 3,000 valid records and three columns: `text`, `label`, and `source`.

**Evidence:** `screenshots/01_Dataset_Loading.png`

---

### Task 2 — Basic Text Preprocessing

Basic text preprocessing was performed to prepare the review text for further analysis and machine learning.

The following preprocessing operations were implemented:

1. Converted text into lowercase.
2. Removed unnecessary characters and punctuation.
3. Removed extra whitespace.
4. Created a cleaned text column.
5. Compared original text with preprocessed text.

The original review text was preserved in the `text` column, while the cleaned text was stored in the `clean_text` column.

**Example:**

| Original Text | Cleaned Text |
|---|---|
| Good case, Excellent value. | good case excellent value |
| Great for the jawbone. | great for the jawbone |
| The mic is great. | the mic is great |

These preprocessing steps helped standardise the text data before feature extraction.

**Evidence:** `screenshots/02_Text_Preprocessing.png`

---

### Task 3 — Explore Text Data

#### 3.1 Positive and Negative Review Examples

Positive and negative reviews were selected from the dataset to understand the differences between the two sentiment classes.

Five positive examples and five negative examples were displayed together with their cleaned text.

**Evidence:** `screenshots/03_Review_Examples.png`

#### 3.2 Frequently Occurring Words

The `Counter` class was used to identify the 20 most frequently occurring words in the cleaned dataset.

The most frequent words included:

| Word | Frequency |
|---|---:|
| the | 1,939 |
| and | 1,129 |
| i | 887 |
| a | 886 |
| is | 753 |
| to | 666 |
| it | 665 |
| this | 639 |
| of | 621 |
| was | 570 |

This analysis helped identify common words across the review dataset.

**Evidence:** `screenshots/04_Frequent_Words.png`

#### 3.3 Positive and Negative Word Frequency Analysis

The word frequencies of positive and negative reviews were analysed separately using `CountVectorizer` with English stop words removed.

The analysis identified words that appeared frequently in positive and negative reviews.

Examples of frequently occurring positive words included:

- great
- good
- best
- love
- excellent
- nice

Examples of frequently occurring negative words included:

- bad
- don't
- worst
- time
- just

Some words appeared frequently in both sentiment classes because they were related to the review topics rather than sentiment alone.

**Evidence:** `screenshots/05_Sentiment_Word_Frequency.png`

---

### Task 4 — Split the Dataset

The dataset was divided into training and testing sets using `train_test_split`.

The following settings were used:

- Test size: 20%
- Training size: 80%
- Random state: 42
- Stratification: Enabled

Stratification was used to maintain the same sentiment class distribution in both sets.

| Dataset | Number of Records |
|---|---:|
| Training set | 2,400 |
| Testing set | 600 |
| Total | 3,000 |

Both the training and testing datasets contained equal numbers of positive and negative reviews.

| Set | Negative | Positive |
|---|---:|---:|
| Training | 1,200 | 1,200 |
| Testing | 300 | 300 |

**Evidence:** `screenshots/06_Dataset_Splitting.png`

---

### Task 5 — Create Bag-of-Words (BOW) Representation

The Bag-of-Words technique was used to convert cleaned review text into numerical features suitable for machine learning.

`CountVectorizer` was used to create the vocabulary and represent each review according to the frequency of words.

The vectorizer was fitted using the training data. The same fitted vectorizer was then used to transform the testing data to maintain a consistent feature space.

#### 5.1 BOW Feature Creation

The BOW representation was successfully created.

| Dataset | Feature Shape |
|---|---|
| Training data | (2400, 4731) |
| Testing data | (600, 4731) |

The vocabulary contained 4,731 unique features.

**Evidence:** `screenshots/07_BOW_Representation.png`

#### 5.2 BOW Feature Example

A sample training review was selected to inspect its numerical representation.

The words in the review were represented as features, with their corresponding word counts.

This demonstrated how text data was transformed into numerical information for machine learning models.

**Evidence:** `screenshots/08_BOW_Features.png`

---

### Task 6 — Train Machine Learning Models

Two traditional machine learning models were trained using the BOW training features:

1. Logistic Regression
2. Linear Support Vector Machine (Linear SVM)

Both models were trained using the same training dataset and BOW feature representation.

The models were successfully trained and used for sentiment classification.

**Evidence:** `screenshots/09_Model_Training.png`

---

### Task 7 — Evaluate Model Performance

The trained models were evaluated using the testing dataset.

The following evaluation metrics were calculated:

- Accuracy
- Precision
- Recall
- F1-score

#### 7.1 Evaluation Results

| Model | Accuracy | Precision | Recall | F1-score |
|---|---:|---:|---:|---:|
| Logistic Regression | 0.8100 | 0.7943 | 0.8367 | 0.8149 |
| Linear SVM | 0.8167 | 0.7987 | 0.8467 | 0.8220 |

Linear SVM achieved slightly higher values for all four evaluation metrics in this experiment.

#### 7.2 Model Comparison

The models were compared using their F1-scores.

- Logistic Regression F1-score: **0.8149**
- Linear SVM F1-score: **0.8220**

Based on the F1-score, Linear SVM was the better-performing model in this experiment.

However, the performance difference was relatively small.

**Evidence:**

- `screenshots/10_Model_Evaluation.png`
- `screenshots/11_Model_Comparison.png`

---

### Task 8 — Test the Model with New Sentences

Both trained models were tested using five new sentences that were not included in the training or testing datasets.

The sentences were preprocessed using the same text-cleaning procedure and converted into BOW features using the fitted vectorizer.

The models then predicted the sentiment of each sentence.

| Sentence | Logistic Regression | Linear SVM |
|---|---|---|
| This product is absolutely amazing and excellent. | Positive | Positive |
| I am very disappointed with this product. | Negative | Negative |
| The quality is good and I really love it. | Positive | Positive |
| This is the worst product I have ever bought. | Negative | Negative |
| The product is okay but nothing special. | Negative | Negative |

Both models produced the same predictions for all five test sentences.

**Evidence:** `screenshots/12_New_Sentence_Testing.png`

---

### Task 9 — Data Visualisation

Matplotlib and Seaborn were used to visualise the dataset and model evaluation results.

#### 9.1 Sentiment Distribution

A bar chart was created to display the distribution of positive and negative reviews.

The dataset contained an equal number of positive and negative reviews:

- Negative reviews: 1,500
- Positive reviews: 1,500

**Evidence:** `screenshots/13_Sentiment_Distribution.png`

#### 9.2 Top 15 Frequently Occurring Words

A horizontal bar chart was created to visualise the 15 most frequently occurring words in the dataset.

The visualisation showed that common words such as `the`, `and`, `i`, and `a` appeared frequently.

**Evidence:** `screenshots/14_Top_15_Words.png`

#### 9.3 Positive vs Negative Word Comparison

A grouped bar chart was created to compare word frequencies between positive and negative reviews.

The visualisation showed differences in the usage of words such as `great`, `good`, `love`, `bad`, and `dont`.

**Evidence:** `screenshots/15_Positive_Negative_Words.png`

#### 9.4 Model Performance Comparison

A grouped bar chart was created to compare Accuracy, Precision, Recall, and F1-score for Logistic Regression and Linear SVM.

The visualisation showed that Linear SVM achieved slightly higher scores across all four metrics in this experiment.

**Evidence:** `screenshots/16_Model_Performance_Graph.png`

#### 9.5 Confusion Matrices

Confusion matrices were created for both models to visualise correct and incorrect classifications.

**Logistic Regression:**

| Actual / Predicted | Negative | Positive |
|---|---:|---:|
| Negative | 235 | 65 |
| Positive | 49 | 251 |

**Linear SVM:**

| Actual / Predicted | Negative | Positive |
|---|---:|---:|
| Negative | 236 | 64 |
| Positive | 46 | 254 |

The confusion matrices showed that both models correctly classified most of the test reviews.

Linear SVM correctly classified slightly more reviews than Logistic Regression in this test.

**Evidence:** `screenshots/17_Confusion_Matrices.png`

---

## 4. Results and Evidence

The practical successfully implemented a complete traditional machine learning sentiment analysis workflow.

The main results were:

- Loaded and combined 3,000 valid labelled reviews from Amazon, IMDb, and Yelp.
- Excluded two invalid records.
- Performed basic text preprocessing.
- Explored positive and negative reviews and word frequencies.
- Split the dataset into 2,400 training records and 600 testing records.
- Created a BOW representation with 4,731 features.
- Trained Logistic Regression and Linear SVM models.
- Evaluated both models using Accuracy, Precision, Recall, and F1-score.
- Tested both models using five new sentences.
- Created visualisations to explore the dataset and compare model performance.

All implementation code, outputs, and evidence screenshots are included in this laboratory folder.

---

## 5. Observations

During this practical, the dataset contained equal numbers of positive and negative reviews, which resulted in a balanced dataset.

Text preprocessing helped standardise the reviews by converting text to lowercase and removing punctuation and unnecessary whitespace. However, preprocessing also removed punctuation that could sometimes provide useful information about the original text.

The word frequency analysis showed that common words appeared frequently in both positive and negative reviews. Therefore, word frequency alone was not sufficient to determine sentiment.

The BOW technique converted text into numerical features that could be used by machine learning algorithms. However, BOW does not preserve the order of words or the context in which they appear.

Both Logistic Regression and Linear SVM achieved reasonably similar evaluation results. Linear SVM performed slightly better in this experiment, with an F1-score of 0.8220 compared with 0.8149 for Logistic Regression.

Both models also produced identical sentiment predictions for the five new test sentences. This demonstrated that the models could classify simple positive and negative sentences, although testing only five sentences does not establish that the models will perform equally well on all unseen data.

The confusion matrices showed that both models made incorrect predictions. Therefore, the models were not perfect and could be improved through further experimentation, feature engineering, or alternative text representation techniques.

---

## 6. Learning Outcomes

After completing this laboratory session, I gained practical experience in:

- Downloading and loading a labelled text dataset.
- Working with Pandas DataFrames.
- Identifying and excluding invalid dataset records.
- Performing basic text preprocessing using Python.
- Exploring positive and negative text data.
- Analysing word frequencies using `Counter` and `CountVectorizer`.
- Splitting datasets into training and testing sets.
- Converting text into numerical features using Bag-of-Words.
- Training Logistic Regression and Linear SVM models.
- Evaluating machine learning models using Accuracy, Precision, Recall, and F1-score.
- Testing trained models using new sentences.
- Creating data visualisations using Matplotlib and Seaborn.
- Interpreting confusion matrices and comparing model performance.

This laboratory helped me understand the basic workflow of a sentiment analysis project using traditional machine learning techniques.

---

## 7. Tools and Libraries

The practical was implemented using Python and the following libraries:

| Library | Purpose |
|---|---|
| Pandas | Data loading, cleaning, and analysis |
| NumPy | Numerical operations |
| Regular Expressions (`re`) | Text preprocessing |
| Counter | Word frequency analysis |
| Scikit-learn | Data splitting, feature extraction, model training, and evaluation |
| Matplotlib | Data visualisation |
| Seaborn | Statistical visualisation |
| Zipfile | Extracting and reading dataset files |
| urllib | Downloading the dataset |

---

## 8. Project Structure

```text
Lab-01-Machine-Learning/
│
├── README.md
│
├── notebook/
│   └── Lab_01_Sentiment_Analysis.ipynb
│
└── screenshots/
    ├── 01_Dataset_Loading.png
    ├── 02_Text_Preprocessing.png
    ├── 03_Review_Examples.png
    ├── 04_Frequent_Words.png
    ├── 05_Sentiment_Word_Frequency.png
    ├── 06_Dataset_Splitting.png
    ├── 07_BOW_Representation.png
    ├── 08_BOW_Features.png
    ├── 09_Model_Training.png
    ├── 10_Model_Evaluation.png
    ├── 11_Model_Comparison.png
    ├── 12_New_Sentence_Testing.png
    ├── 13_Sentiment_Distribution.png
    ├── 14_Top_15_Words.png
    ├── 15_Positive_Negative_Words.png
    ├── 16_Model_Performance_Graph.png
    └── 17_Confusion_Matrices.png
```

---

## 9. Dataset Source

**Dataset:** Sentiment Labelled Sentences

**Source:** UCI Machine Learning Repository

The dataset contains labelled sentences collected from Amazon, IMDb, and Yelp reviews.

Dataset download:

https://archive.ics.uci.edu/static/public/331/sentiment+labelled+sentences.zip

---

## 10. Generative AI Assistance

Generative AI was used as an assistance tool during the practical for technical guidance, code debugging, explaining machine learning concepts, improving implementation, and supporting the organisation and documentation of the portfolio.

The implementation, execution of notebook cells, inspection of outputs, and verification of results were performed as part of the practical workflow.

The use of Generative AI will also be declared according to the module's required GenAI declaration process.
