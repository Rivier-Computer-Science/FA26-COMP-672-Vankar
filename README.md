# Student Feedback Analysis Using Machine Learning and BERT

Reads a student comment and labels it positive, negative or neutral. Compares Naive Bayes, Logistic Regression and SVM (all on TF-IDF) with a fine-tuned BERT. Also counts the topics students mention (teaching, assignments, course materials, exams). A small Streamlit page lets you try comments.

## Files
| File | What it is |
|---|---|
| `student_feedback_analysis.ipynb` | The whole pipeline: data, cleaning, split, models, metrics, uncertainty, ablation, failure analysis, topics, BERT, inference |
| `app.py` | Streamlit page (type a comment, see sentiment, topics and basic stats) |
| `make_report.py` | Rebuilds the PDF report tables and figures from `outputs/` |
| `requirements.txt`, `versions_used.txt` | Packages (and the exact versions used for the classic-model run) |
| `data/` | `course_evaluations.rda` (original), `comments.csv` (id, text, label) |
| `outputs/` | Metrics, predictions with comment ids, split ids, figures |
| `models/` | `best_classic_model.joblib` (used by the app), BERT weights go here when BERT is run |

## Run order
```
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute student_feedback_analysis.ipynb --output student_feedback_analysis.ipynb
streamlit run app.py
python make_report.py
```
Run the notebook before the app, because it saves the model the app loads.

## Data
Course-evaluation comments collected by Welch and Mihalcea (2017), shipped with the R package `sentimentr`
(https://github.com/trinker/sentimentr, file `data/course_evaluations.rda`). 566 comments, scored -1 / 0 / 1,
used as negative / neutral / positive (300 positive, 217 negative, 49 neutral). Check the package license before reusing the data.
The notebook downloads the file if it is missing.

Split: 70/15/15 train/dev/test, stratified by label, `random_state=42`. The exact ids are in `outputs/split_ids.csv`.

## Settings
Seed 42 everywhere. Hyperparameters are picked on the dev set only (grids are in the notebook, section 5).
BERT: `bert-base-uncased`, max length 64, batch 16, lr 2e-5, 4 epochs, best epoch by dev macro F1.
Hardware for the classic-model run: 1 CPU core, 3 GB RAM, no GPU. The whole classic part runs in well under a minute.

## What was and was not run
- Naive Bayes, Logistic Regression, SVM, majority-class baseline, bootstrap intervals, word-pair ablation, repeated splits,
  failure analysis, topics and the Streamlit page: **run and tested**.
- BERT: the code is in section 12 of the notebook, but it **was not run** where this was built (no access to the Hugging Face
  download and no room to install PyTorch). The cell catches that and prints a message instead of failing. Run it on a machine with
  `torch`, `transformers` and internet; it will write `outputs/test_metrics_bert.csv` and `outputs/predictions_bert_test.csv`.
  The BERT code itself has not been executed yet, so expect to fix small things on the first run.

## Acknowledgments
Data: Welch and Mihalcea (2017) via the `sentimentr` package. Libraries: scikit-learn, pandas, NumPy, matplotlib, Streamlit,
Hugging Face Transformers. Textbook: Jurafsky and Martin, *Speech and Language Processing*, 3rd edition draft.
Generative-AI assistance: I used ChatGpt and Gemini to find information, clear my doubts and fix errors that I faced while working on the project.I used these tools for guidance and to help me understand the concepts better and to overcome challenges and complete the project according to the expected requirements.

## Git
The course needs the assigned GitHub repository with real commit history (one commit = score of 0).
Commit as you go, for example: data and split, classic models, evaluation and uncertainty, failure analysis, BERT, app, report.
Then put the final commit id in the report (title page placeholder) and in Canvas.
