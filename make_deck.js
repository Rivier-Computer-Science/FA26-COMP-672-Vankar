const pptxgen = require("pptxgenjs");
const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.title = "Student Feedback Analysis";
const NAVY = "1F3A5F", GREY = "555555", LIGHT = "EEF2F7";
const F = "Calibri";

function slide(title, notes) {
  const s = pres.addSlide();
  s.background = { color: "FFFFFF" };
  s.addShape(pres.ShapeType.rect, { x: 0, y: 0, w: 10, h: 0.9, fill: { color: NAVY }, line: { color: NAVY } });
  s.addText(title, { x: 0.5, y: 0.1, w: 9, h: 0.7, fontFace: F, fontSize: 26, bold: true, color: "FFFFFF", isTextBox: true, margin: 0 });
  if (notes) s.addNotes(notes);
  return s;
}
const bullets = (arr) => arr.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < arr.length - 1, paraSpaceAfter: 8 } }));

// 1 title
let s = pres.addSlide();
s.background = { color: NAVY };
s.addText("Student Feedback Analysis Using Machine Learning and BERT", { x: 0.6, y: 1.2, w: 6.2, h: 1.6, fontFace: F, fontSize: 32, bold: true, color: "FFFFFF", isTextBox: true, margin: 0 });
s.addText("Final project, Speech and Language Processing\n[Your name]   |   Commit: [add commit id]", { x: 0.6, y: 3.2, w: 6.2, h: 1, fontFace: F, fontSize: 16, color: "D6E0EE", isTextBox: true, margin: 0 });
s.addShape(pres.ShapeType.rect, { x: 7.3, y: 1.0, w: 2.1, h: 2.6, fill: { color: LIGHT }, line: { color: "FFFFFF", width: 1 } });
s.addText("Insert headshot here", { x: 7.3, y: 1.9, w: 2.1, h: 0.8, fontFace: F, fontSize: 12, color: GREY, align: "center", isTextBox: true });
s.addText("[Your name], student", { x: 7.1, y: 3.7, w: 2.5, h: 0.4, fontFace: F, fontSize: 12, color: "FFFFFF", align: "center", isTextBox: true });
s.addNotes("Introduce yourself. Say the one-line goal: label a student comment as positive, negative or neutral. Replace the grey box with your headshot and keep the caption under it.");

// 2 problem
s = slide("The problem and the data",
  "Colleges get lots of comments and nobody has time to read them all. The data are 566 real course comments, labeled -1, 0, 1 by the original authors. Neutral is rare, so I use macro F1 as the main number. Success rule was set before looking at the test set.");
s.addText(bullets([
  "Goal: label a student comment positive, negative or neutral, and count topics",
  "Data: 566 real course comments (Welch & Mihalcea 2017, via the sentimentr package)",
  "300 positive, 217 negative, 49 neutral",
  "Split 70/15/15 (train/dev/test), stratified, seed 42. Test used once",
  "Main metric: macro F1 (the small neutral class counts as much as the others)",
]), { x: 0.6, y: 1.3, w: 8.8, h: 3.6, fontFace: F, fontSize: 20, color: "222222", valign: "top", isTextBox: true });

// 3 method
s = slide("What I built",
  "Clean the text, TF-IDF, three classic models. Baselines are always-positive and Naive Bayes. The controlled comparison is single words versus words plus two-word pairs. BERT code is written but not run yet; say this clearly.");
s.addText(bullets([
  "Clean text (lowercase, no punctuation, keep \"not\" and \"isn't\"), split into words",
  "TF-IDF numbers, then Naive Bayes, Logistic Regression, linear SVM",
  "Baselines: always guess \"positive\"; Naive Bayes",
  "Settings picked on the dev set only",
  "Controlled comparison: single words vs. words + two-word pairs",
  "BERT fine-tuning code is written, but NOT run yet",
]), { x: 0.6, y: 1.3, w: 8.8, h: 3.6, fontFace: F, fontSize: 20, color: "222222", valign: "top", isTextBox: true });

// 4 results table
s = slide("Baseline comparison (test set, 85 comments)",
  "All three beat the baseline by a lot. The intervals are wide and overlap, so I cannot rank the three. On other random splits the best model changes.");
const hdr = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: NAVY }, align: "center" } });
const c = (t, o = {}) => ({ text: t, options: Object.assign({ align: "center" }, o) });
s.addTable([
  [hdr("Model"), hdr("Accuracy"), hdr("Macro F1"), hdr("95% interval")],
  [c("Always positive (baseline)", { align: "left" }), c("0.529"), c("0.231"), c("0.198 to 0.259")],
  [c("Naive Bayes", { align: "left" }), c("0.694"), c("0.558"), c("0.416 to 0.706")],
  [c("Logistic Regression", { align: "left" }), c("0.718"), c("0.573"), c("0.434 to 0.724")],
  [c("SVM", { align: "left" }), c("0.765"), c("0.654"), c("0.490 to 0.792")],
  [c("BERT", { align: "left" }), c("not run"), c("not run"), c("not run")],
], { x: 0.6, y: 1.2, w: 8.8, colW: [3.4, 1.5, 1.5, 2.4], fontFace: F, fontSize: 16, border: { type: "solid", color: "BBBBBB", pt: 1 }, rowH: 0.45 });
s.addText("All real models beat the baseline. The three are not separable: intervals overlap and the best model changes on other splits (5 splits: mean F1 0.55 / 0.57 / 0.60).",
  { x: 0.6, y: 4.2, w: 8.8, h: 0.9, fontFace: F, fontSize: 15, color: GREY, isTextBox: true, margin: 0 });

// 5 ablation
s = slide("Controlled comparison: do word pairs help?",
  "Only the features change. Gains are small and every paired interval includes zero, so by my own rule it is not a proven improvement. The negation diagnostic fits the idea for logistic regression but the groups are small.");
s.addTable([
  [hdr("Model"), hdr("Words only"), hdr("Words + pairs"), hdr("Paired 95% interval")],
  [c("Naive Bayes", { align: "left" }), c("0.558"), c("0.598"), c("-0.071 to +0.180")],
  [c("Logistic Regression", { align: "left" }), c("0.573"), c("0.597"), c("-0.020 to +0.068")],
  [c("SVM", { align: "left" }), c("0.654"), c("0.664"), c("-0.052 to +0.081")],
], { x: 0.6, y: 1.2, w: 8.8, colW: [3.0, 1.7, 1.8, 2.3], fontFace: F, fontSize: 16, border: { type: "solid", color: "BBBBBB", pt: 1 }, rowH: 0.45 });
s.addText(bullets([
  "Small gain every time, but every interval includes zero: not a proven improvement",
  "Logistic Regression on comments with \"not\" or \"but\": 0.686 accuracy with words, 0.743 with pairs (35 comments only)",
]), { x: 0.6, y: 3.3, w: 8.8, h: 1.8, fontFace: F, fontSize: 16, color: "222222", valign: "top", isTextBox: true });

// 6 run
s = slide("A representative run",
  "These are the same function calls the Streamlit page uses. Show the page live if you can: type a comment, then an empty one. Point out that the plain statement of fact gets labeled positive.");
s.addTable([
  [hdr("Comment"), hdr("Output")],
  [c("The professor explains things clearly and the lectures are great.", { align: "left" }), c("positive; teaching", { align: "left" })],
  [c("The homework was way too long and the textbook was useless.", { align: "left" }), c("negative; assignments, course materials", { align: "left" })],
  [c("He isn't a good lecturer.", { align: "left" }), c("negative; teaching", { align: "left" })],
  [c("The class meets on Tuesdays and Thursdays.", { align: "left" }), c("positive (wrong, it is neutral)", { align: "left" })],
  [c("(empty text)  /  zzxq blorf wibble", { align: "left" }), c("no label, message shown", { align: "left" })],
], { x: 0.6, y: 1.2, w: 8.8, colW: [5.2, 3.6], fontFace: F, fontSize: 14, border: { type: "solid", color: "BBBBBB", pt: 1 }, rowH: 0.5 });

// 7 failure
s = slide("One failure: words the model never saw",
  "24 of 85 test comments were wrong. Neutral is the weakest class: 1 of 7 found. Example 565: 'hate' never appears in training, so the model can't use it. The number 545 even leans positive in the model.");
s.addImage({ path: "outputs/confusion_matrix.png", x: 0.5, y: 1.1, w: 3.9, h: 3.35 });
s.addText(bullets([
  "\"I hate eecs 545.\" labeled positive. \"hate\" and \"horrible\" never appear in the training comments",
  "Neutral comments: only 1 of 7 found (34 in training)",
  "\"EECS 388 was not fun.\" labeled positive: single words miss how \"not\" and \"fun\" combine",
  "Course numbers act as clues (545, 388 lean positive)",
]), { x: 4.6, y: 1.2, w: 5.0, h: 3.8, fontFace: F, fontSize: 15, color: "222222", valign: "top", isTextBox: true });

// 8 conclusion
s = slide("What the evidence says",
  "Be direct about what was and was not done. Next steps: run BERT, get more neutral examples, split by course.");
s.addText(bullets([
  "TF-IDF models beat guessing by about 0.3 to 0.4 macro F1",
  "The three cannot be told apart with 85 test comments",
  "Word pairs: small gain, not proven",
  "Weak spots: neutral comments, negation, unseen words",
  "Not done: BERT results. The code is ready but has not been run",
  "Next: run BERT, more neutral data, split by course",
]), { x: 0.6, y: 1.3, w: 8.8, h: 3.8, fontFace: F, fontSize: 20, color: "222222", valign: "top", isTextBox: true });

pres.writeFile({ fileName: "Student_Feedback_Presentation.pptx" }).then(() => console.log("ok"));
