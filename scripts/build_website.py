"""Build the professor's three static pages from executed notebook outputs.

Run from any directory: python scripts/build_website.py
Only the Python standard library is needed. No model is trained here.
"""
import csv
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
S = json.loads((ROOT / 'results/summary.json').read_text())
METRICS = S['metrics']
MODELS = [m['Model'] for m in METRICS]
NN = next(m for m in METRICS if m['Model'] == 'Neural network')
BEST = min(METRICS, key=lambda m: m['MAE'])
REPO = 'https://github.com/maxiou33/engr1050-parkinsons-ml'
# Use the permanent branch so source links survive deletion of the development branch.
SOURCE = REPO + '/blob/main/'
with (ROOT / 'results/example_predictions.csv').open() as f:
    EXAMPLES = list(csv.DictReader(f))
with (ROOT / 'data/parkinsons_updrs.data').open() as f:
    DATA = list(csv.DictReader(f))


def figure(name, alt, caption):
    return f'<figure><a href="figures/{name}.png" aria-label="Open full-size figure: {escape(alt, quote=True)}"><img src="figures/{name}.png" alt="{escape(alt, quote=True)}" loading="lazy"></a><figcaption>{caption} <a href="figures/{name}.png">View full size</a>.</figcaption></figure>'


def notebook_screenshot(name, alt, caption):
    path = f'screenshots/{name}.png'
    return f'<figure><a href="{path}" aria-label="Open full-size notebook screenshot: {escape(alt, quote=True)}"><img src="{path}" alt="{escape(alt, quote=True)}" loading="lazy"></a><figcaption>{caption} <a href="{path}">View full size</a>.</figcaption></figure>'


def metric_table():
    rows = ''.join(f'<tr><th scope="row">{m["Model"]}</th><td>{m["MAE"]:.3f}</td><td>{m["RMSE"]:.3f}</td><td>{m["R2"]:.3f}</td></tr>' for m in METRICS)
    return f'<div class="table-wrap"><table><caption>All {S["test_recordings"]:,} held-out recordings from {len(S["test_patients"])} patients</caption><thead><tr><th scope="col">Model</th><th scope="col">MAE ↓</th><th scope="col">RMSE ↓</th><th scope="col">R² ↑</th></tr></thead><tbody>' + rows + '</tbody></table></div>'


FOOTER = f'''
<footer>
  <h2>Sources &amp; reproducibility</h2>
  <p><a href="{SOURCE}parkinsons_motor_severity.ipynb">Executed notebook &amp; source code</a> ·
  <a href="{SOURCE}STUDY_GUIDE.md">Study guide</a> · <a href="results/summary.json">Run metadata</a> ·
  <a href="{REPO}">GitHub repository</a></p>
  <p><strong>Dataset:</strong> Tsanas, A. &amp; Little, M. (2009). <cite>Parkinsons Telemonitoring.</cite>
  <a href="https://doi.org/10.24432/C5ZS3N">UCI dataset DOI</a> ·
  <a href="https://archive.ics.uci.edu/dataset/189/parkinsons+telemonitoring">UCI source</a> ·
  <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.
  Original files are preserved unchanged in the repository.</p>
  <p><strong>Research:</strong> Tsanas et al. (2010). <cite>Accurate telemonitoring of Parkinson's disease progression by noninvasive speech tests.</cite>
  IEEE Transactions on Biomedical Engineering, 57(4), 884–893.
  <a href="https://doi.org/10.1109/TBME.2009.2036000">Paper DOI</a>.</p>
  <p><strong>AI-use disclosure:</strong> ChatGPT assisted with project planning. OpenAI Codex assisted with implementation, including the notebook, code, website, explanations,
  study guide, and verification. All reported metrics and plots come from executing the notebook on the original UCI data;
  no observations or results were invented.</p>
  <p>ENGR 1050 · <a href="https://natrask.github.io/engr1050-fall2026/NewMaterial/FinalProject/rubric.html">Official rubric</a> ·
  Three-page format adapted from the <a href="https://natrask.github.io/engr1050-project-template/">course website template</a>.</p>
</footer>'''


def page(filename, title, number, content, script=''):
    nav = ' '.join(f'<a href="{path}"' + (' aria-current="page"' if path == filename else '') + f'>{label}</a>'
                   for path, label in [('index.html', '01 Overview'), ('components.html', '02 Components'), ('demo.html', '03 Final demo')])
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="ENGR 1050: predicting motor UPDRS from 16 voice features, with reproducible patient-separated results.">
  <title>{escape(title)} | Parkinson's voice study</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header"><a class="brand" href="index.html">VOICE / MOTOR</a><nav aria-label="Main navigation">{nav}</nav></header>
<main id="main"><p class="eyebrow">ENGR 1050 / Final project / {number}</p>{content}</main>
{FOOTER}
{script}
</body>
</html>
'''
    (ROOT / filename).write_text(html)


comparison = figure('model_comparison', 'Held-out MAE, RMSE, and R squared for the mean baseline, linear regression, and neural network.',
                    'Actual test results from the executed notebook. Lower errors and higher R² are better. The baseline wins on this split.')
page('index.html', 'Overview', '01', f'''
<h1>Predicting Parkinson's Motor Symptom Severity Using Voice Measurements and Machine Learning</h1>
<p class="lede">Can a voice measurement help estimate motor symptoms in a person the model has never seen?</p>
<ul class="goals">
  <li><strong>Goal.</strong> Use 16 acoustic voice features to predict <code>motor_UPDRS</code>, comparing a mean baseline,
  linear regression, and a small PyTorch neural network on patients held out from training.</li>
  <li><strong>Achievement.</strong> Verified {S['observations']:,} recordings from {S['patients']} patients, ran the complete notebook,
  and evaluated all three models. The {BEST['Model'].lower()} had the lowest test MAE ({BEST['MAE']:.3f} points).
  The network's MAE was {NN['MAE']:.3f} and R² was {NN['R2']:.3f}; the learned models did not beat the baseline on this split.</li>
</ul>
<div class="facts" aria-label="Experiment at a glance">
  <p><strong>42</strong><span>patients</span></p><p><strong>16</strong><span>voice features</span></p>
  <p><strong>33 / 9</strong><span>train / test patients</span></p><p><strong>100</strong><span>training epochs</span></p>
</div>
<h2>Why study the voice?</h2>
<p>Motor UPDRS is the motor-examination score of the Unified Parkinson's Disease Rating Scale: clinicians use it to assess
movement symptoms, with higher scores indicating greater severity. Parkinson's disease can also affect the control of muscles
used for speech, producing a softer voice, reduced pitch variation, or less clear speech. Because voice can be recorded at home,
acoustic measurements could help researchers study symptom changes between clinic visits. This motivates
<a href="https://doi.org/10.1109/TBME.2009.2036000">research into remote monitoring</a>; it does not make a voice prediction a substitute
for a clinical examination. Our held-out results below show the limits of this particular approach.</p>
<h2>The result, including its limits</h2>
<p>Predicting severity for unfamiliar patients proved difficult. This is a completed computational experiment with a
limited predictive result. A higher motor UPDRS score means more severe motor symptoms; this project does not diagnose Parkinson's disease.</p>
{comparison}
<p class="next"><a href="components.html">Explore the computational components →</a> <a href="demo.html">See real predictions →</a></p>
''')

feature_rows = [
 ('Pitch variation', 'Jitter(%), Jitter(Abs), Jitter:RAP, Jitter:PPQ5, Jitter:DDP', '5'),
 ('Amplitude variation', 'Shimmer, Shimmer(dB), Shimmer:APQ3, Shimmer:APQ5, Shimmer:APQ11, Shimmer:DDA', '6'),
 ('Noise / tone', 'NHR, HNR', '2'),
 ('Complexity / pitch variation', 'RPDE, DFA, PPE', '3')]
features_html = ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td><td>{c}</td></tr>' for a, b, c in feature_rows)
page('components.html', 'Computational components', '02', f'''
<h1>From recordings to a testable prediction.</h1>
<p class="lede">Six computational components, with the evidence each one produces. The notebook contains every step in Python.</p>
<section><h2><span class="step">01</span> Original data &amp; acoustic inputs</h2>
<p>The UCI Parkinson's Telemonitoring dataset records people with early-stage Parkinson's disease over six months at home.
Each row is one voice recording. We verified <strong>5,875 rows, 42 patients, 22 columns, and zero missing entries</strong>,
and checked the original data file's SHA-256 fingerprint. The supplied file already contains extracted voice measurements;
we do not process raw audio.</p>
<div class="table-wrap"><table><caption>The 16 input features</caption><thead><tr><th scope="col">Meaning</th><th scope="col">Columns</th><th scope="col">Count</th></tr></thead><tbody>{features_html}</tbody></table></div>
<p>The target is <code>motor_UPDRS</code>. Patient ID, age, sex, test time, and <code>total_UPDRS</code> are excluded from model inputs.</p>
{figure('exploration', 'Motor UPDRS histogram and recording counts for all 42 patients.', 'The data contain repeated recordings and unequal numbers of recordings per person.')}
</section>
<section><h2><span class="step">02</span> Separate patients before learning</h2>
<p>An 80/20 group split with seed 42 gives <strong>33 training patients ({S['train_recordings']:,} recordings)</strong> and
<strong>9 test patients ({S['test_recordings']:,} recordings)</strong>. Nine is 20% of 42 rounded up; row counts are not forced into an 80/20 ratio.
An assertion checks that no patient appears in both sets. This tests generalization to unfamiliar people.</p>
{figure('patient_split', 'Recording counts colored by training or test patient assignment.', 'Every patient has one color: all of their recordings stay together. The split is saved in results/split_assignments.csv.')}
</section>
<section><h2><span class="step">03</span> Scale with training statistics</h2>
<p><code>StandardScaler.fit_transform</code> learns each feature's mean and standard deviation from training rows only.
<code>transform</code> applies those same numbers to test rows. The target stays in motor UPDRS points.</p>
<p class="formula">Scaled input = (input − training mean) / training standard deviation</p>
{figure('preprocessing', 'Training and test jitter distributions before and after using the training scaler.', 'Example: Jitter(%). Training features become zero-mean and unit-standard-deviation; test features need not. Scaling does not remove outliers or guarantee a normal distribution.')}
</section>
<section><h2><span class="step">04</span> Fit two simple references</h2>
<p>The <strong>mean baseline</strong> predicts {S['baseline_prediction']:.3f} for every recording, using only the training target mean.
<strong>Linear regression</strong> learns a weighted sum of the 16 standardized inputs plus an intercept.
Both are fitted using training data. Their held-out predictions below demonstrate their behavior.</p>
<div class="equation" aria-labelledby="linear-equation-title">
<h3 id="linear-equation-title">Linear regression: a weighted sum</h3>
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block" aria-label="y hat equals b plus the sum from j equals 1 to 16 of w j times x j">
  <mrow><mover><mi>y</mi><mo>^</mo></mover><mo>=</mo><mi>b</mi><mo>+</mo>
  <munderover><mo>∑</mo><mrow><mi>j</mi><mo>=</mo><mn>1</mn></mrow><mn>16</mn></munderover>
  <msub><mi>w</mi><mi>j</mi></msub><msub><mi>x</mi><mi>j</mi></msub></mrow>
</math>
<p>Here, <var>x</var><sub>j</sub> is one standardized voice feature, <var>w</var><sub>j</sub> is its learned weight,
<var>b</var> is the intercept, and ŷ is the predicted motor score. Fitting chooses the weights and intercept that minimize
the training squared errors.</p>
<p class="course-connection"><strong>ENGR 1050 connection:</strong> the NumPy and linear-systems ideas in Lecture 12 turn a list of
measurements into a vector and this sum into a dot product. Fitting the coefficients is an optimization problem, connecting to Lecture 22.</p>
</div>
{figure('actual_vs_predicted', 'Actual versus predicted motor scores for the mean baseline, linear regression, and neural network.', 'Each dot is a held-out recording; the dashed diagonal means perfect prediction. The baseline forms a horizontal line because it always predicts the same value.')}
</section>
<section><h2><span class="step">05</span> Train a small neural network</h2>
<p>PyTorch connects <strong>16 → 32 → 16 → 1</strong> units. ReLU follows each hidden layer; the output is a single unconstrained score.
There are {S['parameters']:,} trainable weights and biases.</p>
<div class="equation" aria-labelledby="relu-equation-title">
<h3 id="relu-equation-title">ReLU: a nonlinear function</h3>
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block" aria-label="ReLU of z equals the maximum of zero and z">
  <mrow><mi mathvariant="normal">ReLU</mi><mo>(</mo><mi>z</mi><mo>)</mo><mo>=</mo>
  <mi mathvariant="normal">max</mi><mo>(</mo><mn>0</mn><mo>,</mo><mi>z</mi><mo>)</mo></mrow>
</math>
<p><var>z</var> is a hidden neuron's weighted sum plus its bias. ReLU returns zero for a negative input and returns the input
otherwise. Applying it between linear layers lets the network represent nonlinear relationships. The final output layer stays linear.</p>
<p class="course-connection"><strong>ENGR 1050 connection:</strong> ReLU is a function with an if/else rule, linking the control-flow
and function concepts in Lectures 2 and 4 to the layered models introduced in Lecture 24 on deep learning.</p>
</div>
{figure('architecture', 'Network diagram: 16 inputs, 32 hidden neurons with ReLU, 16 hidden neurons with ReLU, one regression output.', 'A Linear layer computes weighted sums; ReLU sets negative hidden values to zero. These nonlinear steps let the network fit more complex patterns.')}
<p>Training uses <strong>MSE loss, Adam, learning rate 0.001, batches of 128, and exactly 100 epochs</strong>.
Each batch clears gradients, predicts, calculates loss, backpropagates, and updates the weights. Settings were fixed in advance;
there is no hyperparameter search or early stopping.</p>
<div class="equation" aria-labelledby="mse-equation-title">
<h3 id="mse-equation-title">Mean squared error: the quantity training minimizes</h3>
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block" aria-label="MSE equals one over n times the sum from i equals 1 to n of the squared difference between y hat i and y i">
  <mrow><mi mathvariant="normal">MSE</mi><mo>=</mo><mfrac><mn>1</mn><mi>n</mi></mfrac>
  <munderover><mo>∑</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi></munderover>
  <msup><mrow><mo>(</mo><msub><mover><mi>y</mi><mo>^</mo></mover><mi>i</mi></msub><mo>−</mo>
  <msub><mi>y</mi><mi>i</mi></msub><mo>)</mo></mrow><mn>2</mn></msup></mrow>
</math>
<p><var>y</var><sub>i</sub> is the actual score, ŷ<sub>i</sub> is the prediction, and <var>n</var> is the number of recordings
being averaged. During each update, <var>n</var> is the batch size (up to 128); the epoch-loss plot averages over all training recordings.
Squared errors have units of points² and give larger mistakes more influence.</p>
<p class="course-connection"><strong>ENGR 1050 connection:</strong> Lectures 22–23 cover optimization, automatic differentiation,
and gradient descent. <code>loss.backward()</code> computes gradients of this loss, and Adam uses those gradients to update the weights
inside the training loop. The <a href="https://natrask.github.io/engr1050-fall2026/">course schedule</a> lists these topics.</p>
</div>
{figure('training_loss', 'Training mean squared error across all 100 epochs.', f'End-of-epoch training MSE fell from {S["initial_training_mse"]:.3f} to {S["final_training_mse"]:.3f} points². This measures fit to training patients, not generalization. Test loss was not used to select an epoch.')}
</section>
<section><h2><span class="step">06</span> Evaluate &amp; preserve the evidence</h2>
<p>After training, all models predict the same held-out recordings. We calculate MAE, RMSE, and R² and save every prediction,
patient assignment, scaler statistic, and epoch loss. The website is built from those saved outputs.</p>
{comparison}
<p><a href="results/metrics.csv">Download model metrics</a> · <a href="results/test_predictions.csv">All test predictions</a> ·
<a href="results/per_patient_metrics.csv">Per-patient metrics</a> · <a href="results/scaler_statistics.csv">Training scaler</a></p>
</section>
<p class="next"><a href="demo.html">See the final prediction demonstration →</a></p>
''')

example_rows = ''.join(f'''<tr><th scope="row">{int(float(r['subject#']))}</th><td>{int(r['source_row'])}</td>
<td>{float(r['actual_motor_UPDRS']):.3f}</td><td>{float(r['Mean baseline']):.3f}</td>
<td>{float(r['Linear regression']):.3f}</td><td>{float(r['Neural network']):.3f}</td><td>{float(r['network_absolute_error']):.3f}</td></tr>''' for r in EXAMPLES)
demo_records = []
for row in EXAMPLES:
    record = {'patient': int(float(row['subject#'])), 'source_row': int(row['source_row']),
              'actual': float(row['actual_motor_UPDRS']), 'predicted': float(row['Neural network']),
              'error': float(row['network_absolute_error'])}
    record['features'] = {name: float(DATA[record['source_row']][name]) for name in S['features']}
    demo_records.append(record)
options = ''.join(f'<option value="{i}">Patient {r["patient"]} · source row {r["source_row"]}</option>' for i, r in enumerate(demo_records))
script = '<script id="saved-examples" type="application/json">' + json.dumps(demo_records).replace('<', '\\u003c') + '</script>\n<script src="demo.js" defer></script>'
page('demo.html', 'Final prediction demo', '03', f'''
<h1>A prediction for an unseen patient.</h1>
<p class="lede">Input: 16 acoustic measurements. Output: an estimated motor UPDRS score. Evaluation: compare that estimate with the dataset's score.</p>
<p>The complete notebook loads the data, separates patients, standardizes the inputs, fits three models, and evaluates predictions.
The demo below displays <strong>saved predictions from that executed notebook</strong>. It does not record your voice or run a model in your browser.</p>
<section class="demo-panel" aria-labelledby="example-title">
<h2 id="example-title">Inspect a real held-out recording</h2>
<p>We show the first row in source-file order for each test patient, without selecting examples by prediction quality.</p>
<label for="patient-select">Choose a saved recording</label>
<select id="patient-select">{options}</select>
<div id="prediction-readout" class="facts" aria-live="polite"></div>
<details><summary>View this recording's 16 acoustic inputs</summary><div id="feature-readout" class="table-wrap"></div></details>
<noscript><p>The full example table below works without JavaScript.</p></noscript>
<p class="small">Source rows are zero-based positions in the original data, excluding the header. All selected patients were held out from training.</p>
</section>
<p class="small">On a narrow screen, scroll the example table horizontally to see all three predictions and the network error.</p>
<div class="table-wrap" tabindex="0" role="region" aria-label="Example predictions, horizontally scrollable"><table><caption>One real example per held-out patient · scores and errors in motor UPDRS points</caption>
<thead><tr><th scope="col">Patient</th><th scope="col">Source row</th><th scope="col">Actual</th><th scope="col">Mean</th><th scope="col">Linear</th><th scope="col">Network</th><th scope="col">Network |error|</th></tr></thead>
<tbody>{example_rows}</tbody></table></div>
<h2>How well did the models perform?</h2>
<p>The table below uses <strong>every held-out recording</strong>, not just the nine examples. MAE is average absolute error;
RMSE penalizes larger errors more. Both are in motor UPDRS points. R² compares squared error with predicting the test mean:
1 is perfect, 0 matches that reference, and negative values are worse. Our baseline uses the training mean, so its R² is not exactly zero.</p>
{metric_table()}
<aside class="finding"><h2>The baseline was strongest on this split.</h2>
<p>The network's MAE was {NN['MAE']:.3f} points and its R² was {NN['R2']:.3f}. Lower training loss did not translate into better
predictions for unseen patients. The learned models did not demonstrate an advantage over a constant prediction in this experiment.</p></aside>
<section aria-labelledby="notebook-evidence-title">
<h2 id="notebook-evidence-title">Inside the executed Python notebook</h2>
<p>These screenshots were captured from an HTML rendering of the notebook's existing saved code and outputs.
No cells were rerun and no values were changed for these images. The first shows the prediction and evaluation code with its metric table;
the second shows the actual output table for the same nine examples used above.</p>
{notebook_screenshot('notebook-prediction-metrics', 'Screenshot of executed notebook cell In 9, showing held-out neural-network predictions, metric calculations, and the actual three-model metric table.', 'Notebook cell In [9]: the network predicts from X_test_scaled, then all three models are compared with y_test. The saved metric output reports the same errors and negative R² values shown above.')}
{notebook_screenshot('notebook-example-predictions', 'Screenshot of the saved notebook output listing the first recording for each of nine held-out patients, actual motor UPDRS, all model predictions, and network absolute errors.', 'First saved output of cell In [10]: nine real held-out examples, rounded to three decimals by the notebook. The unlabeled leftmost column is the original DataFrame index, also recorded as source_row.')}
<p><a href="{SOURCE}parkinsons_motor_severity.ipynb">Read the full executed notebook</a> ·
<a href="screenshots/README.md">Screenshot provenance</a> · <a href="results/example_predictions.csv">Download these example predictions</a></p>
</section>
{figure('actual_vs_predicted', 'All held-out actual and predicted motor scores; the learned models show substantial scatter away from the perfect-prediction diagonal.', 'These are real model outputs. Large distances from the diagonal represent prediction errors.')}
{comparison}
<h2>What this result can—and cannot—tell us</h2>
<ul>
<li><strong>Small patient sample:</strong> there are 42 patients, only 9 in this test set, and one fixed random split. Results can change with other held-out patients.</li>
<li><strong>Correlated observations:</strong> repeated recordings are not independent people. Metrics weight recordings equally, so patients with more recordings contribute more.
<a href="results/per_patient_metrics.csv">Per-patient results</a> reveal how performance differs.</li>
<li><strong>Interpolated targets:</strong> UCI describes the motor scores as linearly interpolated between clinical assessments, not a fresh assessment for each recording.</li>
<li><strong>Limited scope:</strong> this is severity estimation within an early-stage Parkinson's cohort, not diagnosis, treatment advice, or proof that voice causes symptom changes.
The model has no clinical validation, uncertainty intervals, or guaranteed score bounds.</li>
<li><strong>Next step:</strong> evaluate patient-level cross-validation and a larger independent cohort. Future tuning should use separate validation patients and preserve a fresh final test set.</li>
</ul>
<p><a href="results/test_predictions.csv">Download every test prediction</a> · <a href="results/training_history.csv">Download the 100-epoch training history</a> ·
<a href="{SOURCE}parkinsons_motor_severity.ipynb">Inspect and rerun the complete notebook</a></p>
''', script)
print('Built index.html, components.html, and demo.html from executed results.')
