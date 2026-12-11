# Screenshots of the executed notebook

These PNGs are browser screenshots of the saved, executed [Python notebook](../parkinsons_motor_severity.ipynb), not recreated tables or generated illustrations. The notebook was exported to HTML with nbconvert's `classic` template, without an execution preprocessor, and rendered in headless Chromium at a 1440 × 1200 viewport with device scale factor 1.

| Screenshot | Captured region |
|---|---|
| `notebook-prediction-metrics.png` | The full input of code cell `In [9]` (cell ID `c424eb52`) and its first saved output: the three-model metrics table |
| `notebook-example-predictions.png` | The first saved output of code cell `In [10]` (cell ID `dd3e8563`): all nine example predictions |

Source: `parkinsons_motor_severity.ipynb` from main commit `0578ced`.

Notebook SHA-256: `23b2f61c31c0d57ddb4202b0c488124d3d440a57604c5c6a057b5c99d752c331`.

No cells were executed, model weights updated, data replaced, output values edited, or screenshot text overlaid. Screenshots capture contiguous regions of the unmodified HTML export. The notebook itself is unchanged from main.

The metric table is the saved `display(metrics.round(3))` output. The example table is the saved `display(examples.round(3))` output. Rounding is already part of the original notebook. The unlabeled index column and `source_row` both refer to the original row positions.

To reproduce the rendering without training, run this from the repository root in the project Python environment:

```sh
python -m jupyter nbconvert --to html --template classic \
  --output parkinsons-executed-notebook --output-dir /tmp \
  parkinsons_motor_severity.ipynb
```

Do not add `--execute`. Serve the exported HTML through a local static HTTP server, open it in a browser, and capture the regions described above. All displayed numbers can be cross-checked against the notebook and the [metrics](../results/metrics.csv) and [example predictions](../results/example_predictions.csv) CSVs.
