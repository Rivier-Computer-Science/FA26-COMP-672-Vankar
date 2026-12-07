import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether

O = "outputs/"
m = pd.read_csv(O+"test_metrics_all.csv", index_col=0)
ci = pd.read_csv(O+"bootstrap_ci_classic.csv", index_col=0)
ab = pd.read_csv(O+"ablation_word_pairs.csv", index_col=0)
rs = pd.read_csv(O+"repeated_splits.csv", index_col=0)
dg = pd.read_csv(O+"diagnostic_negation.csv", index_col=0)
tp = pd.read_csv(O+"topic_sentiment.csv", index_col=0)

ss = getSampleStyleSheet()
B = ParagraphStyle("B", parent=ss["BodyText"], fontName="Times-Roman", fontSize=11, leading=15, spaceAfter=7)
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontName="Times-Bold", fontSize=15, spaceBefore=12, spaceAfter=6)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName="Times-Bold", fontSize=12, spaceBefore=8, spaceAfter=4)
T = ParagraphStyle("T", parent=ss["Title"], fontName="Times-Bold", fontSize=19, leading=23)
CAP = ParagraphStyle("CAP", parent=B, fontSize=9.5, leading=12, textColor=colors.HexColor("#333333"), spaceAfter=10)
SM = ParagraphStyle("SM", parent=B, fontSize=9.5, leading=12)
CELL = ParagraphStyle("CELL", parent=B, fontSize=8.5, leading=10.5, spaceAfter=0)

def P(t, s=B): return Paragraph(t, s)
def tab(rows, widths=None, head=True):
    data = [[Paragraph(str(c), CELL) for c in r] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    st = [("GRID", (0,0), (-1,-1), 0.4, colors.grey), ("VALIGN", (0,0), (-1,-1), "TOP"),
          ("TOPPADDING", (0,0), (-1,-1), 3), ("BOTTOMPADDING", (0,0), (-1,-1), 3)]
    if head: st.append(("BACKGROUND", (0,0), (-1,0), colors.HexColor("#E8E8E8")))
    t.setStyle(TableStyle(st)); return t
f3 = lambda x: f"{x:.3f}"

S = []
S += [P("Student Feedback Analysis Using Machine Learning and BERT", T),
      P("<para align='center'>[Your name] &nbsp;|&nbsp; Final project, Speech and Language Processing<br/>"
        "Repository: [assigned GitHub link] &nbsp;|&nbsp; Final commit: [add commit id]</para>", B)]
S += [P("Abstract", H1),
 P("Colleges collect a lot of written feedback from students and nobody has time to read all of it. This project builds a small "
   "system that labels a student comment as positive, negative or neutral and counts which topics students bring up. "
   "I compared three classic models (Naive Bayes, Logistic Regression, linear SVM) on TF-IDF features against a majority-class baseline, "
   "on 566 real student comments about university courses. On the held-out test set (85 comments) the SVM got the best macro F1 "
   f"({f3(m.loc['SVM','f1'])}), then Logistic Regression ({f3(m.loc['Logistic Regression','f1'])}) and Naive Bayes ({f3(m.loc['Naive Bayes','f1'])}), "
   f"all well above the baseline ({f3(m.loc['Majority class (baseline)','f1'])}). The differences <i>between</i> the three models are small compared to the "
   "uncertainty: the 95% bootstrap intervals overlap heavily, and on other random splits the order changes. A controlled test of adding two-word features "
   "(to help with negation) gave small gains that were not clearly different from zero. The neutral class is the main weakness: "
   "it is only 8.7% of the data and the best dev model finds one of seven neutral test comments. A BERT fine-tuning step is written and included in the "
   "notebook, but it could not be run in the environment where this was built, so <b>no BERT results are reported here</b>.")]

S += [P("1. Problem Statement and Motivation", H1),
 P("Universities ask students to comment on teachers, courses and exams. Reading hundreds of comments by hand is slow, so a program that sorts them "
   "into positive, negative and neutral, and shows what they are about, would help an instructor or a department see problems sooner. "
   "The intended users are instructors and program staff reading end-of-term feedback."),
 P("<b>Experimental question.</b> How well can TF-IDF based classifiers separate positive, negative and neutral student comments, and does "
   "adding two-word features (so that phrases like \"not good\" are visible) improve macro F1 on the same split?"),
 P("<b>Input and output.</b> Input: one short English comment (median 13 words). Output: one of three labels, plus any of four topics found in the comment. "
   "<b>Metric:</b> macro F1 on the test set (every class counts equally, which matters because neutral is rare). Accuracy, macro precision and macro recall "
   "are also reported, as in the proposal. "
   "<b>Success criterion</b> (set before looking at the test set): a model is clearly useful if it beats the majority-class baseline by a margin "
   "outside its bootstrap interval; the word-pair change counts as a real improvement only if the paired 95% interval of the F1 difference stays above zero. "
   "<b>Scope and budget:</b> one CPU core and 3 GB of RAM, no GPU and no paid services, so the classic models are the part I can run reliably here.")]

S += [P("2. Data and Task Description", H1),
 P("The data are the course-evaluation comments from Welch and Mihalcea (2017), distributed with the R package <i>sentimentr</i>. "
   "There are 566 comments, each already scored -1, 0 or 1; I treat these as negative, neutral and positive without changing any text or label. "
   "The counts are 300 positive, 217 negative and 49 neutral. There are no repeated comments. The comments are mostly about computer-science and "
   "electrical-engineering courses at one university, so they say a lot about those courses and may not carry over to other subjects or schools. "
   "I did not check the data license in detail; anyone reusing the data should read the package's terms."),
 P("<b>Split.</b> 70% train (396), 15% dev (85), 15% test (85), stratified by label with seed 42; the ids are saved in <font face='Courier'>outputs/split_ids.csv</font>. "
   "All settings (smoothing, regularization strength, word pairs or not) are chosen on dev. The test set is scored once. "
   "The data have no student or course id, so I could not split by student or course. This is a real limitation: comments about the same course "
   "(for example \"EECS 545\") appear in both train and test, so the model may partly learn course numbers instead of opinions.")]

tbl_split = [["Part", "Comments", "Positive", "Negative", "Neutral"],
             ["Train", 396, 210, 152, 34], ["Dev", 85, 45, 32, 8], ["Test", 85, 45, 33, 7]]
S += [tab(tbl_split, [1.2*inch]+[1.1*inch]*4), P("Table 1. Size and label mix of each part of the split.", CAP)]

S += [P("3. Method and Connection to Course Content", H1),
 P("<b>Cleaning and words.</b> Comments are lowercased, punctuation is removed (apostrophes are kept so \"isn't\" stays one word) and the text is split on spaces. "
   "I kept small words like \"not\" and \"but\" because they change what a comment means. This is the text normalization and tokenization step from "
   "the early chapters of the textbook (Chapter 2)."),
 P("<b>TF-IDF.</b> Each comment becomes a vector with one number per word. A word counts more if it appears often in the comment and less if it appears in "
   "almost every comment, so common words like \"the\" carry little weight. This is the vector-space view of text from the chapters on classification and "
   "vector semantics (Chapters 4 and 5, which is how the project description pairs them for text classification)."),
 P("<b>Models.</b> Naive Bayes multiplies word probabilities per class and is the simplest. Logistic Regression learns a weight per word and turns the sum into class "
   "probabilities. The linear SVM learns a boundary that separates classes with as wide a gap as possible. All three are trained on the same TF-IDF vectors. "
   "I used the scikit-learn versions unchanged; what I wrote is the cleaning, the split, tuning on dev, and the evaluation code."),
 P("<b>Baselines.</b> (1) Majority class: always say \"positive\". (2) Naive Bayes on TF-IDF, the simplest real model, as the reference for the other two."),
 P("<b>BERT (planned, not run).</b> BERT reads raw text with its own subword tokenizer and gives each word a vector that depends on the words around it, "
   "so it can in principle tell \"not good\" from \"good\". The plan is to fine-tune <i>bert-base-uncased</i> with Hugging Face Transformers on the same split "
   "(max length 64, batch 16, learning rate 2e-5, 4 epochs, best epoch chosen on dev). This links to the transformer and contextual-representation chapters "
   "(around Chapters 9 and 10 in the project description's list). The code is in the notebook but was not executed in my environment, so I make no claim about how BERT performs here. "
   "Please check the chapter numbers against your copy of the textbook before submitting."),
 P("<b>Topics.</b> For teaching, assignments, course materials and exams I wrote a short keyword list for each (listed in the notebook) and count the comments that "
   "contain at least one keyword. This is a plain keyword match, not a trained topic model.")]

S += [P("4. Experimental Setup", H1),
 P("<b>Tuning on dev.</b> Naive Bayes smoothing (0.01 to 1), and the C value for Logistic Regression (0.1 to 100) and SVM (0.01 to 10), picked by dev macro F1. "
   "The chosen values were alpha = 0.1, C = 3 (LR) and C = 1 (SVM) for single words. "
   "<b>Metrics.</b> Accuracy, and macro-averaged precision, recall and F1 (the average of the three per-class scores, so the small neutral class counts as much as the large positive class). "
   "<b>Uncertainty.</b> A bootstrap over the 85 test comments: resample comments with replacement 2000 times and recompute macro F1. The resampling unit is one comment. "
   "This captures which comments happened to land in the test set; it does <i>not</i> capture training randomness or a different split, so I also repeated the whole "
   "procedure (including tuning) on five other random splits (seeds 1 to 5). "
   "<b>Controlled comparison.</b> Single words versus single words plus two-word pairs, with the same split, the same tuning procedure and the same test set; only the features change. "
   "<b>Environment.</b> Python 3.12, scikit-learn 1.9.1, one CPU core, 3 GB RAM. The whole classic experiment runs in well under a minute.")]

S += [P("5. Results", H1)]
rows = [["Model", "Accuracy", "Macro precision", "Macro recall", "Macro F1", "95% CI for F1"]]
for n in m.index:
    rows.append([n, f3(m.loc[n,'accuracy']), f3(m.loc[n,'precision']), f3(m.loc[n,'recall']), f3(m.loc[n,'f1']),
                 f"{f3(ci.loc[n,'95% CI low'])} to {f3(ci.loc[n,'95% CI high'])}"])
rows.append(["BERT", "not run", "not run", "not run", "not run", "not run"])
S += [P("5.1 Main comparison", H2),
      P("Table 2 shows test results. All three real models are clearly better than always guessing \"positive\" (the baseline's interval does not overlap with any of them). "
        "The ranking by test F1 is SVM, then Logistic Regression, then Naive Bayes, but the intervals are wide (roughly 0.42 to 0.79) and overlap almost completely. "
        "The paired differences in the notebook all include zero (for example SVM minus Naive Bayes: +0.096, interval -0.022 to +0.253). "
        "So on this data I cannot say one of the three is better than another."),
      tab(rows, [1.75*inch, 0.75*inch, 1.0*inch, 0.85*inch, 0.75*inch, 1.2*inch]),
      P("Table 2. Test-set results (85 comments). Precision, recall and F1 are macro averages. The interval is a 95% bootstrap over test comments. "
        "BERT is listed because the proposal includes it, but it was not run.", CAP)]

pc = [["Class", "Test comments", "LR precision", "LR recall", "LR F1", "SVM precision", "SVM recall", "SVM F1"],
      ["negative", 33, "0.67", "0.73", "0.70", "0.71", "0.76", "0.74"],
      ["neutral", 7, "1.00", "0.14", "0.25", "0.67", "0.29", "0.40"],
      ["positive", 45, "0.75", "0.80", "0.77", "0.81", "0.84", "0.83"]]
S += [P("5.1.1 Results by class", H2),
      P("The macro numbers hide how uneven the classes are (Table 2b). Both models do reasonably on positive and negative comments (F1 about 0.70 to 0.83). "
        "On neutral comments, Logistic Regression has perfect precision (1.00) only because it labeled a single comment neutral and got it right; its recall is 0.14, so it finds 1 of 7. "
        "The SVM finds 2 of 7 (recall 0.29). A change of one comment moves these neutral numbers a lot, which is why the macro F1 intervals are so wide. "
        "In practice this means the macro F1 gap between SVM and Logistic Regression comes mostly from one or two neutral comments, not from a general improvement."),
      tab(pc, [0.8*inch, 0.8*inch, 0.8*inch, 0.75*inch, 0.65*inch, 0.85*inch, 0.75*inch, 0.65*inch]),
      P("Table 2b. Per-class test results for Logistic Regression (LR) and SVM.", CAP)]
S += [P("Another point: the model chosen on dev was Logistic Regression (dev F1 0.587 versus 0.586 for SVM, basically a tie), while SVM scored higher on the test set. "
        "I kept the dev-based choice for the app and did not switch after seeing test results, since that would use the test set for model selection.")]

rows = [["Model", "Words only", "Words + pairs", "Difference", "Paired 95% interval"]]
for n in ab.index:
    rows.append([n, f3(ab.loc[n,'words only']), f3(ab.loc[n,'words + pairs']), f"{ab.loc[n,'difference']:+.3f}",
                 f"{ab.loc[n,'diff CI low']:+.3f} to {ab.loc[n,'diff CI high']:+.3f}"])
S += [P("5.2 Controlled comparison: word pairs", H2),
      P("Adding two-word features raised test macro F1 slightly for all three models (by 0.010 to 0.041), but every paired interval includes zero, "
        "so by the success criterion I set earlier this is <b>not</b> a demonstrated improvement. The direction is what I expected for negation, but the evidence is too weak "
        "to say more. Note that with word pairs the dev-chosen regularization became much weaker (C = 100 for Logistic Regression), "
        "meaning the model had many more features to fit on only 396 training comments."),
      tab(rows, [1.7*inch, 1.0*inch, 1.1*inch, 0.9*inch, 1.6*inch]),
      P("Table 3. Single words versus single words plus word pairs (test macro F1, same split, same tuning procedure).", CAP)]

rows = [["Split"] + list(rs.columns)] + [[i] + [f3(v) for v in r] for i, r in rs.iterrows()]
rows.append(["Mean"] + [f3(v) for v in rs.mean()]); rows.append(["Std"] + [f3(v) for v in rs.std()])
S += [P("5.3 Other random splits", H2),
      P("Across five other splits (Table 4) the average macro F1 is about 0.55 to 0.60 for all three models, and the spread from split to split (about 0.09 to 0.10) is "
        "bigger than the gap between models. The best model changes depending on the split (for example, Naive Bayes is best on seed 2, SVM on seed 3). "
        "This agrees with the bootstrap result: with 566 comments the three classic models are not separable."),
      tab(rows, [1.0*inch, 1.2*inch, 1.5*inch, 1.0*inch]),
      P("Table 4. Test macro F1 on five other random 70/15/15 splits, tuning on each split's own dev part.", CAP)]

S += [P("5.4 Topics", H2),
      Image(O+"topic_counts.png", width=4.2*inch, height=2.24*inch),
      P("Figure 1. Number of comments (out of 566) that mention each topic, using the keyword lists.", CAP)]
rows = [["Topic", "Comments", "Negative", "Neutral", "Positive"]] + [[i, int(r.comments), int(r.negative), int(r.neutral), int(r.positive)] for i, r in tp.iterrows()]
S += [P("Teaching is mentioned most (178 comments), then assignments (63), course materials (49) and exams (18); 297 comments matched none of the lists. "
        "Teaching comments lean positive (101 of 178), while assignment and course-material comments are split about evenly between positive and negative. "
        "Since 297 comments (about half) matched no keyword, these counts are a rough picture, not a full topic breakdown."),
      tab(rows, [1.6*inch, 1.0*inch, 1.0*inch, 1.0*inch, 1.0*inch]),
      P("Table 5. Sentiment label counts for comments that mention each topic (a comment can appear under more than one topic).", CAP)]

S += [P("6. Failure Analysis and Limitations", H1),
 P("The best dev model (Logistic Regression) got 61 of 85 test comments right and 24 wrong. Figure 2 shows where. "
   "Negative and positive comments are mixed up with each other in 9 + 9 cases, and the neutral class is almost never found: "
   "only 1 of 7 neutral comments was labeled neutral (3 went to negative and 3 to positive)."),
 Image(O+"confusion_matrix.png", width=3.4*inch, height=2.9*inch),
 P("Figure 2. Confusion matrix of Logistic Regression on the test set. Rows are the true labels.", CAP),
 P("I looked at all 24 mistakes and grouped them. Examples (comment id in brackets):"),
 P("<b>Negation and \"not\" phrases (several cases).</b> \"EECS 388 was not fun.\" [506] was predicted positive. \"The lectures for EECS 421 weren't very good.\" [127] "
   "and \"Professor Castaldo's section of eecs 545 wasn't very good.\" [280] were also predicted positive, while \"EECS 498 was not too hard and I enjoyed the material.\" [248] "
   "(truly positive) was predicted negative. With single words the model sees \"fun\" or \"good\" and \"not\" as separate clues and cannot tell how they combine."),
 P("<b>Strong negative words the model never saw.</b> \"EECS523 WAS HORRIBLE AND I NEVER WANT TO TAKE COMPUTER SCIENCE AGAIN.\" [247] and \"I hate eecs 545.\" [565] were predicted positive. "
   "I checked the saved Logistic Regression model: the words \"horrible\" and \"hate\" do not appear anywhere in the training comments (they occur in only 1 and 2 comments of the whole file), "
   "so the model cannot use them at all. In [565] the only known clue left is the number 545, which the model links to the positive class (weight +0.68 for positive, -0.31 for negative). "
   "This is an unknown-word problem: opinion words that are missing from a small training set give the model nothing to work with. "
   "\"Don't take EECS 230!\" [267] has almost no opinion words at all."),
 P("<b>Mixed comments with \"but\" or \"even though\".</b> [555], [38] and [110] contain both praise and complaints (\"...taught me a lot, but I felt it could have taught much more\" [152], labeled neutral). "
   "These are hard for a bag of words because the label depends on the overall balance, and even a human labeler could disagree."),
 P("<b>Neutral comments.</b> Neutral is only 34 of the 396 training comments. Comments like \"One of the instructors, Works also teach 588 in many semesters.\" [428] "
   "state a fact. The model has little to learn from, and it sent that one to negative. The demo in the notebook shows the same problem: "
   "\"The class meets on Tuesdays and Thursdays.\" is labeled positive."),
 P("<b>Course names and numbers.</b> Some mistakes (for example [565], [516], [280] all about EECS 545) involve the same course appearing in training and test. "
   "In the saved Logistic Regression model the tokens \"545\" and \"388\" both have positive weights (+0.68 and +1.00 toward positive), even though several test comments about them are negative. Since there is no course id to split on, I cannot tell how much the models rely on these tokens overall. This could make scores look different from what "
   "a new course would get."),
 P("<b>Successes</b> were mostly comments with clear opinion words, for example \"Professor Calvin was a great professor.\" [51] (positive) and "
   "\"I should not have taken 995. I did not like it.\" [421] (negative, where the repeated negative words helped).")]

rows = [["Group", "Comments", "Logistic Regression", "LR + pairs", "SVM", "SVM + pairs", "Naive Bayes", "NB + pairs"]]
for g, r in dg.iterrows():
    rows.append([g, int(r['n comments'])] + [f3(r[c]) for c in ["Logistic Regression (words)", "Logistic Regression (+pairs)", "SVM (words)", "SVM (+pairs)", "Naive Bayes (words)", "Naive Bayes (+pairs)"]])
S += [P("<b>Diagnostic test.</b> To check the negation explanation, I split the test set into comments that contain a negation word or \"but\" (35) and ones that do not (50) "
        "and compared accuracy (Table 6). For Logistic Regression, accuracy on negation comments is lower (0.686 versus 0.740) and word pairs raise it to 0.743 on that group. "
        "That fits the explanation, but the groups are small (35 and 50 comments), SVM shows no such gap with words only (0.771 versus 0.760), "
        "and the differences are only a few comments. So the negation story is plausible and only partly supported. It is not proven."),
      tab(rows, [1.5*inch, 0.65*inch, 0.85*inch, 0.65*inch, 0.55*inch, 0.75*inch, 0.8*inch, 0.65*inch]),
      P("Table 6. Test accuracy on comments with and without a negation word or \"but\".", CAP),
      P("<b>Limitations.</b> Small data (85 test comments, 7 neutral). One university, mostly engineering courses. No split by course or student. "
        "Labels come from one source and I did not check how they were made. Topic counts use simple keyword lists. "
        "BERT was not run, so the comparison of classic models against a pretrained transformer, which was the main idea in the proposal, is still open.")]


S += [P("7. Demonstration and Boundary Cases", H1),
 P("The notebook function <font face='Courier'>predict_comment</font>, which the Streamlit page also uses, returns a label and topics for normal comments and a message instead of a label for inputs it cannot handle. "
   "Table 7 shows what it did on a few inputs. These are only a few hand-picked examples to show the behavior, not an evaluation."),
 tab([["Input", "Output"],
      ["The professor explains things clearly and the lectures are great.", "positive; topics: teaching"],
      ["The homework was way too long and the textbook was useless.", "negative; topics: assignments, course materials"],
      ["He isn't a good lecturer.", "negative; topics: teaching"],
      ["The class meets on Tuesdays and Thursdays.", "positive (wrong: this is a neutral statement)"],
      ["(empty text) or only spaces", "no label; message: nothing to analyse"],
      ["!!! ??? ...", "no label; message: no words"],
      ["zzxq blorf wibble", "no label; message: none of the words were seen in training"],
      ["None, or a number such as 12345", "no label; message: nothing to analyse"]], [3.6*inch, 2.9*inch]),
 P("Table 7. Behavior of the inference function on normal and unusual inputs (Logistic Regression, words only).", CAP),
 P("The fourth row is a useful reminder of the neutral-class problem: a plain statement of fact gets a confident-looking \"positive\" because the model has seen so few neutral examples. "
   "The Streamlit page shows a note about this under each prediction. The page also shows the label counts and the topic table for the 566 comments, which is the \"basic feedback statistics\" part of the proposal.")]

S += [P("8. Reproducibility", H1),
 P("Everything needed to rerun the classic-model experiments is in the repository: the notebook (run top to bottom), the original data file and a CSV copy with comment ids, the split ids, "
   "all metric tables and test predictions with ids (so each reported number can be recomputed), the saved model used by the app, a requirements file and the package versions used. "
   "Seeds are fixed at 42 (and 1 to 5 for the extra splits). The README lists the run order and commands. "
   "The BERT cell lists its model name, settings and seed, but it has not been executed, so its outputs and saved weights do not exist yet. "
   "The submission also needs the real Git history in the assigned repository; this report has a placeholder for the final commit id.")]

S += [P("9. Ethics and Responsible Use", H1),
 P("<b>Privacy and permission.</b> Student comments can identify people, including professors named in them (several comments name instructors). Real use needs the "
   "institution's permission, removal of names where possible, and a plan for who can see results. "
   "<b>Fairness.</b> The model was trained on comments from one school and mostly one field. Student writing differs across languages, dialects and "
   "cultures, and sentiment tools often do worse on writing styles they have seen less of; I did not measure this. "
   "<b>Using the output.</b> Predicted sentiment should not be used to judge, rank or punish an instructor. With about 72% accuracy on this test set and almost no neutral recall, "
   "it can only help someone decide which comments to read first. A person should read the comments behind any decision. "
   "<b>Compute.</b> The classic models run in seconds on a laptop CPU. Fine-tuning BERT costs much more compute and energy, which should be weighed against any gain over these small models."),
 ]
S += [P("10. Conclusion", H1),
 P("<b>What the evidence supports.</b> (1) Any of the three TF-IDF models is much better than guessing the most common label, by roughly 0.3 to 0.4 macro F1, and this is outside the uncertainty. "
   "(2) The models are not separable on 85 test comments: the gaps between them are within the bootstrap intervals and change with the split. "
   "(3) Word pairs gave small, consistent but statistically unclear gains. (4) Most remaining errors are on neutral, negated or mixed comments or on words the model never saw. "
   "<b>What it does not support.</b> It does not show that TF-IDF models are as good as BERT, or that they would work on other schools or subjects, because neither was tested. "
   "In terms of cost, the classic models train in seconds on a CPU; any BERT gain would have to be large to justify the extra compute."),
 P("On 566 real student comments, TF-IDF with Naive Bayes, Logistic Regression or SVM clearly beats a majority-class baseline "
   f"(macro F1 about 0.56 to 0.65 against 0.23), but the three models cannot be told apart given the uncertainty. Adding word pairs helped a little in every case and "
   "was not shown to be a real improvement. The neutral class is the clear weak spot, and negation and mixed comments cause many of the other errors. "
   "The comparison with BERT that the proposal asks for is not done: the fine-tuning code is written but has not been run. "
   "The next steps are to run BERT, get more neutral examples, and split by course.")]

S += [P("Acknowledgment of tools and sources", H1),
 P("An AI assistant (Claude) helped write the notebook, the Streamlit page and the first draft of this report, and ran the classic-model experiments. "
   "[Replace this with your own description of what you ran, checked and changed.] Reused libraries: scikit-learn, pandas, NumPy, matplotlib, Streamlit and Hugging Face Transformers.")]

S += [P("References", H1)]
refs = [
 "Jurafsky, D., and Martin, J. H. <i>Speech and Language Processing</i>, 3rd edition draft, August 2026.",
 "Welch, C., and Mihalcea, R. 2017. Targeted sentiment to understand student comments. In <i>Proceedings of the 8th International Joint Conference on Natural Language Processing</i>. "
 "(Data as distributed in the R package sentimentr, https://github.com/trinker/sentimentr.) [Please check this citation against the original paper.]",
 "Pedregosa, F., et al. 2011. Scikit-learn: Machine learning in Python. <i>Journal of Machine Learning Research</i>, 12, 2825-2830.",
 "Devlin, J., Chang, M.-W., Lee, K., and Toutanova, K. 2019. BERT: Pre-training of deep bidirectional transformers for language understanding. <i>Proceedings of NAACL-HLT 2019</i>.",
 "Wolf, T., et al. 2020. Transformers: State-of-the-art natural language processing. <i>Proceedings of EMNLP 2020: System Demonstrations</i>.",
]
for r in refs: S.append(P(r, SM))

def foot(c, d):
    c.setFont("Times-Roman", 9); c.drawCentredString(letter[0]/2, 0.5*inch, str(d.page))
SimpleDocTemplate("Student_Feedback_Report.pdf", pagesize=letter, leftMargin=1*inch, rightMargin=1*inch,
                  topMargin=0.9*inch, bottomMargin=0.9*inch, title="Student Feedback Analysis").build(S, onFirstPage=foot, onLaterPages=foot)
print("done")
