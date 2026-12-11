# Verification record

The project was checked using the original UCI data and the installed Python environment recorded in `results/summary.json`. The original implementation and subsequent refinements are documented below.

## Executed computation

- Downloaded the original UCI archive successfully; preserved both source files unchanged and verified their fingerprints.
- Verified 5,875 rows, 42 patients, 22 columns, 16 acoustic predictors, and no missing values.
- Executed the complete notebook in a fresh Python kernel and saved all 10 code-cell outputs without execution errors.
- Checked the patient split: 33 training patients / 4,640 recordings; 9 test patients / 1,235 recordings; zero patient overlap.
- Independently checked saved scaler statistics against means and population standard deviations calculated from training rows only.
- Verified 100 training epochs and seven generated figures embedded in the notebook.
- Independently recomputed MAE, RMSE, and R² from saved predictions, including all 27 patient/model combinations.
- Matched every saved actual test score to its original source row, and each browser example's 16 feature values to the original data.

Run `python scripts/verify_project.py` to repeat these numerical and local-file checks. Run `python scripts/execute_notebook.py` to repeat the computation, followed by `python scripts/build_website.py` to refresh the website.

## Website checks

A local static HTTP server and headless Chromium were used to inspect all three pages at 1440px desktop and 390px mobile widths:

- Every image loaded; no page-level horizontal overflow or JavaScript errors.
- Exactly two list items on the overview, one main heading per page, and correct current-page navigation.
- All nine demo selections displayed the saved actual score, network prediction, absolute error, and 16 input features.
- Local navigation, result downloads, images, CSS, and JavaScript were reachable.
- With JavaScript disabled, the nine-row example table and three-row metric table remained available.
- Figures can be opened at full size, and the wide example table scrolls horizontally on small screens.
- Original example text and media were removed.

The UCI landing page, UCI dataset DOI, Creative Commons license, official rubric, and course template links returned HTTP 200. The study DOI resolved to IEEE document 5339170, whose endpoint returned HTTP 202. GitHub source links now target `main` so they survive deletion of the development branch. The notebook and study-guide URLs on `main` returned HTTP 200 during the submission-refinement checks.

`git diff --check` and Python compilation of the helper scripts passed.

## Previous link and disclosure review

After updating the links and disclosures, the numerical audit, local-link checks, desktop/mobile browser checks, Python compilation, and `git diff --check` were rerun successfully. All website GitHub file links use `main` and point to tracked files included in this pull request. Disclosures credit ChatGPT for project planning and Codex for implementation throughout the website, generator, notebook, README, and study guide.

No models were retrained. Compared with the reviewed implementation, the original data, result files, and figures are byte-for-byte unchanged. Notebook code cells, saved outputs, execution counts, and metadata are unchanged; only the Markdown disclosure was edited.

## Scope of verification

These checks establish that the notebook ran, saved outputs match the original data, and the static site works locally. They do not establish clinical usefulness. The mean baseline had the best held-out performance; the network's negative R² is reported honestly.

The original project was merged into `main` through PR #1. The submission refinements described below are on a separate branch and have not been merged or deployed by this work. The published Pages site must be checked after approval and deployment before the course submission. Source links use `main` and do not depend on retaining a development branch.


## Submission refinements

Started from main commit `0578ced` (the merge of PR #1). Added biological motivation, native MathML equations for linear regression, ReLU, and MSE, and explanations tied to the verified ENGR 1050 lecture topics. Removed the public footer's instructional sentence while retaining the ChatGPT/Codex disclosure.

Two genuine screenshots were captured from an HTML export of the existing executed notebook. The export only renders saved cells and outputs; it does not execute Python cells. Screenshot regions, cell IDs, source commit, and notebook fingerprint are documented in [screenshots/README.md](screenshots/README.md).

Final checks passed:

- Existing numerical audit: saved metrics independently recomputed, data fingerprint and patient split verified, and training-only scaler statistics checked.
- Headless Chromium at 1440px and 390px: all three pages, all figures and notebook screenshots, three rendered equations, all nine interactive examples and their 16 inputs, and no page-level overflow or JavaScript errors.
- Clicked all three navigation links and checked 20 local link targets over HTTP. All eight result downloads matched their on-disk files byte-for-byte.
- Verified the example and metric tables remain available with JavaScript disabled, and retained both AI credits while removing the public footer instruction.
- External source, course, dataset, license, template, notebook, and study-guide links returned HTTP 200. The research DOI resolves to IEEE document 5339170 (HTTP 202).
- Python helper compilation and `git diff --check` passed.
- Compared against main: the complete notebook, dataset, existing figures, result files, requirements, and interactive demo logic are unchanged. No model was retrained; architecture, methodology, and all numerical results are preserved.
