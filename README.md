# Predicting Parkinson's Motor Symptom Severity Using Voice Measurements and Machine Learning

ENGR 1050 final project: a reproducible regression experiment and the professor's three-page static website. The executed notebook uses the original UCI Parkinson's Telemonitoring data: **5,875 recordings, 42 patients, and 16 acoustic inputs**.

## Read the project

- [Overview](index.html): exactly two main bullets covering the goal and achievement.
- [Computational components](components.html): data, patient split, scaling, models, training, and evaluation with figures.
- [Final demo](demo.html): actual held-out predictions, metrics, and limitations.
- [Executed notebook](parkinsons_motor_severity.ipynb): complete code, explanations, and saved outputs.
- [Study guide](STUDY_GUIDE.md): beginner-friendly explanation of the methods and Python.

The review branch contains the completed changes. Main is not merged or deployed by this work. GitHub Pages must publish the approved root directory to show the final site. The intended Pages address is [maxiou33.github.io/engr1050-parkinsons-ml/](https://maxiou33.github.io/engr1050-parkinsons-ml/); until approved changes are deployed, it may show the original template or be unavailable. Do not submit that address until its contents have been checked.

## Actual result

Patient-separated 80/20 split, seed 42: **33 training patients / 4,640 recordings** and **9 test patients / 1,235 recordings**. Twenty percent of 42 rounds up to 9; the row proportions are not forced to 80/20. Features use training-only means and standard deviations. Models use no demographic or clinical-score predictors.

| Model | MAE (points) | RMSE (points) | R² |
|---|---:|---:|---:|
| Mean baseline | 6.907 | 7.815 | -0.048 |
| Linear regression | 7.061 | 8.726 | -0.306 |
| PyTorch neural network | 7.600 | 9.625 | -0.589 |

The baseline performed best on this held-out set. The network is 16 → 32 → 16 → 1 with hidden ReLU activations, MSE loss, Adam (learning rate 0.001), batches of 128, and exactly 100 epochs. Its lower training loss did not translate into better performance for unfamiliar patients. These are genuine computed results, not selected or fabricated scores.

This is an educational severity-estimation project, not a diagnostic or clinical tool. The dataset contains repeated recordings and interpolated motor scores. There is one split and only nine held-out patients. See the website and study guide for the full limitations.

## Run from a fresh Python environment

Python 3.12 is recommended. In a terminal at the repository root:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyter lab
```

On Windows, activate with `.venv\Scripts\activate` instead. Open `parkinsons_motor_severity.ipynb`, choose **Restart Kernel and Run All**, and save the notebook. The code must run from the repository root. It is CPU-only and does not require a GPU, paid API, or backend.

For noninteractive execution, use:

```sh
python scripts/execute_notebook.py
python scripts/build_website.py
python scripts/verify_project.py
```

The notebook recreates the figures and result files. The website builder reads them and writes the three HTML pages; it uses only the Python standard library. If you intentionally change the experiment, also update the explanatory results in this README and the study guide. Seed 42 and deterministic CPU operations make a run repeatable in the same environment; exact floating-point results may differ across package versions. The tested versions are recorded in `results/summary.json`.

The original data are committed, so reruns can work offline. If `data/parkinsons_updrs.data` is missing, the notebook downloads the original UCI ZIP and verifies its SHA-256. Retrieval or fingerprint errors stop the run; there is no synthetic fallback.

## Preview the three-page site

```sh
python -m http.server 3000
```

Open `http://localhost:3000/index.html` on the machine running the server. For a remote Cloud computer, use a configured service preview or SSH forwarding. Pages are static, and the demo's JavaScript only displays saved predictions. The example table also works with JavaScript disabled.

After review and approval, merge the project branch and configure GitHub Pages to deploy `main` / root if it is not configured already. Check every page on the resulting public site in a private browser window before submitting the site URL. This implementation does not merge or change Pages settings automatically.

## Evidence and provenance

| Artifact | Contents |
|---|---|
| `results/summary.json` | Source URL, data hash, features, patient IDs, settings, actual metrics, software versions |
| `results/test_predictions.csv` | Every held-out source row, actual score, and all three predictions |
| `results/example_predictions.csv` | First source-file row for each held-out patient; no selection by error |
| `results/metrics.csv` | Aggregate held-out MAE, RMSE, R² |
| `results/per_patient_metrics.csv` | The same metrics separately for each held-out patient |
| `results/split_assignments.csv` | Train/test membership for every source row |
| `results/scaler_statistics.csv` | Each feature's training mean and standard deviation |
| `results/training_history.csv` | End-of-epoch training MSE for all 100 epochs |

`source_row` is zero-based and excludes the CSV header. No test data are used to fit the scaler, train weights, choose an epoch, or tune model settings. Aggregate metrics weight recordings equally, not patients equally.

Original data SHA-256: `f2c7d5025dec4e92e7feae367a5f7ccf58789a10ac6b54bdf15976c599f9dd39`.

## Citations and disclosure

Dataset: Tsanas, A. & Little, M. (2009). *Parkinsons Telemonitoring* [Dataset]. UCI Machine Learning Repository. [Dataset DOI](https://doi.org/10.24432/C5ZS3N), [UCI source](https://archive.ics.uci.edu/dataset/189/parkinsons+telemonitoring), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original data and `.names` documentation are preserved unchanged. The original `.names` attribute count is stale; the actual file has 22 columns.

Study: Tsanas, A., Little, M. A., McSharry, P. E., & Ramig, L. O. (2010). *Accurate telemonitoring of Parkinson's disease progression by noninvasive speech tests*. IEEE Transactions on Biomedical Engineering, 57(4), 884–893. [DOI: 10.1109/TBME.2009.2036000](https://doi.org/10.1109/TBME.2009.2036000).

Website structure adapted from the [course template](https://natrask.github.io/engr1050-project-template/). [Official rubric](https://natrask.github.io/engr1050-fall2026/NewMaterial/FinalProject/rubric.html): three pages, presentation 50 points, technical merit 50 points. No oral presentation is required.

**AI-use disclosure:** ChatGPT assisted with project planning. OpenAI Codex assisted with implementation, explanations, the website, study guide, and verification scripts. All data come from UCI; metrics and figures come from executing the notebook. The student should review and understand the work before submission.
