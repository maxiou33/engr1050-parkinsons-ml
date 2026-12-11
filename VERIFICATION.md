# Verification record

The completed review branch was checked using the original UCI data and the installed Python environment recorded in `results/summary.json`.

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

The UCI landing page, UCI dataset DOI, Creative Commons license, official rubric, and course template links returned HTTP 200. The study DOI resolved to IEEE document 5339170, whose endpoint returned HTTP 202. GitHub source links target the review branch so reviewers can read the code before a merge.

`git diff --check` and Python compilation of the helper scripts passed.

## Scope of verification

These checks establish that the notebook ran, saved outputs match the original data, and the static site works locally. They do not establish clinical usefulness. The mean baseline had the best held-out performance; the network's negative R² is reported honestly.

Main has not been merged and GitHub Pages has not been redeployed by this work. The published Pages site must be checked after approval and deployment before the course submission. The review-branch source links should be retained or updated to `main` before deleting that branch.
