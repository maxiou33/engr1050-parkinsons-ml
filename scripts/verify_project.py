"""Audit executed evidence, recompute metrics, and check local website links.

Run after execute_notebook.py and build_website.py. Raises on any mismatch.
"""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote, urlparse
import hashlib
import json
import numpy as np
import pandas as pd
import nbformat

ROOT = Path(__file__).resolve().parents[1]
s = json.loads((ROOT / 'results/summary.json').read_text())
df = pd.read_csv(ROOT / 'data/parkinsons_updrs.data')
assert hashlib.sha256((ROOT / 'data/parkinsons_updrs.data').read_bytes()).hexdigest() == s['dataset_sha256']
assert df.shape == (5875, 22) and df['subject#'].nunique() == 42
assert len(s['features']) == 16
assert not df.isna().any().any()
assert set(s['train_patients']).isdisjoint(s['test_patients'])
assert set(s['train_patients'] + s['test_patients']) == set(df['subject#'])
assert len(s['train_patients']) == 33 and len(s['test_patients']) == 9
train = df[df['subject#'].isin(s['train_patients'])]
test = df[df['subject#'].isin(s['test_patients'])]
assert len(train) == s['train_recordings'] and len(test) == s['test_recordings']
assignments = pd.read_csv(ROOT / 'results/split_assignments.csv')
assert assignments['source_row'].tolist() == df.index.tolist()
assert assignments['subject#'].tolist() == df['subject#'].tolist()
assert assignments['split'].tolist() == np.where(df['subject#'].isin(s['train_patients']), 'train', 'test').tolist()
scaler = pd.read_csv(ROOT / 'results/scaler_statistics.csv')
assert scaler['feature'].tolist() == s['features']
np.testing.assert_allclose(scaler['training_mean'], train[s['features']].mean(), atol=1e-12)
np.testing.assert_allclose(scaler['training_std'], train[s['features']].std(ddof=0), atol=1e-12)
preds = pd.read_csv(ROOT / 'results/test_predictions.csv')
assert preds['source_row'].tolist() == test.index.tolist()
np.testing.assert_array_equal(preds['subject#'], test['subject#'])
np.testing.assert_allclose(preds['actual_motor_UPDRS'], test['motor_UPDRS'])
np.testing.assert_allclose(preds['Mean baseline'], train['motor_UPDRS'].mean())
np.testing.assert_allclose(preds['network_absolute_error'], abs(preds['actual_motor_UPDRS'] - preds['Neural network']), rtol=1e-5)


def recompute(actual, predicted):
    # Independent formulas, rather than calling the notebook's sklearn helpers.
    error = np.asarray(actual, dtype=float) - np.asarray(predicted, dtype=float)
    denominator = ((actual - np.mean(actual)) ** 2).sum()
    return {'MAE': np.abs(error).mean(), 'RMSE': np.sqrt(np.mean(error ** 2)),
            'R2': 1 - np.sum(error ** 2) / denominator}


metrics = pd.read_csv(ROOT / 'results/metrics.csv')
for model in s['metrics']:
    calculated = recompute(preds['actual_motor_UPDRS'], preds[model['Model']])
    csv_row = metrics.set_index('Model').loc[model['Model']]
    for metric, value in calculated.items():
        # Allow float32 output rounding from PyTorch/sklearn, but not reporting errors.
        np.testing.assert_allclose(value, model[metric], atol=2e-6, rtol=1e-6)
        np.testing.assert_allclose(value, csv_row[metric], atol=2e-6, rtol=1e-6)
patient_metrics = pd.read_csv(ROOT / 'results/per_patient_metrics.csv')
assert len(patient_metrics) == 27
for row in patient_metrics.to_dict('records'):
    patient = preds[preds['subject#'] == row['patient_id']]
    assert len(patient) == row['recordings']
    for metric, value in recompute(patient['actual_motor_UPDRS'], patient[row['Model']]).items():
        np.testing.assert_allclose(value, row[metric], atol=2e-5, rtol=1e-6)
examples = pd.read_csv(ROOT / 'results/example_predictions.csv')
pd.testing.assert_frame_equal(examples, preds.groupby('subject#', sort=True).head(1).reset_index(drop=True))
history = pd.read_csv(ROOT / 'results/training_history.csv')
assert history['epoch'].tolist() == list(range(1, 101))
assert np.isfinite(history['train_mse']).all()
assert s['architecture'] == [16, 32, 16, 1] and s['epochs'] == 100
nb = nbformat.read(ROOT / 'parkinsons_motor_severity.ipynb', as_version=4)
nbformat.validate(nb)
cells = [c for c in nb.cells if c.cell_type == 'code']
assert [c.execution_count for c in cells] == list(range(1, len(cells) + 1))
assert not any(o.output_type == 'error' for c in cells for o in c.outputs)
assert sum('image/png' in o.get('data', {}) for c in cells for o in c.outputs) == 7
expected_figures = {'exploration', 'patient_split', 'preprocessing', 'architecture',
                    'training_loss', 'actual_vs_predicted', 'model_comparison'}
assert {p.stem for p in (ROOT / 'figures').glob('*.png')} == expected_figures
for p in (ROOT / 'figures').glob('*.png'):
    assert p.read_bytes().startswith(b'\x89PNG\r\n\x1a\n')


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids, self.images = [], set(), []
        self.lis = 0
        self.in_main = False
        self.main_lis = 0
        self.h1s = 0
        self.in_json = False
        self.json_text = ''

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if 'id' in attrs:
            assert attrs['id'] not in self.ids, 'Duplicate HTML id'
            self.ids.add(attrs['id'])
        if tag == 'main': self.in_main = True
        if tag == 'li':
            self.lis += 1
            self.main_lis += self.in_main
        if tag == 'h1': self.h1s += 1
        if tag in ['a', 'link', 'script', 'img']:
            link = attrs.get('href') or attrs.get('src')
            if link: self.links.append(link)
        if tag == 'img':
            assert attrs.get('alt'), 'Missing image description'
            self.images.append(attrs['src'])
        if tag == 'script' and attrs.get('id') == 'saved-examples': self.in_json = True

    def handle_endtag(self, tag):
        if tag == 'main': self.in_main = False
        if tag == 'script': self.in_json = False

    def handle_data(self, data):
        if self.in_json: self.json_text += data


pages = {}
for filename in ['index.html', 'components.html', 'demo.html']:
    parser = PageParser()
    text = (ROOT / filename).read_text()
    parser.feed(text)
    assert parser.h1s == 1
    for obsolete in ['Team Hover', 'Raspberry Pi', 'potentiometer', 'final-demo.mp4']:
        assert obsolete.lower() not in text.lower()
    pages[filename] = parser
assert pages['index.html'].main_lis == 2 and pages['index.html'].lis == 2
for filename, parser in pages.items():
    for link in parser.links:
        url = urlparse(link)
        if url.scheme or url.netloc: continue
        target = (ROOT / filename).parent / unquote(url.path) if url.path else ROOT / filename
        assert target.is_file(), f'Broken link: {filename} -> {link}'
        if url.fragment:
            assert target.name in pages and url.fragment in pages[target.name].ids
records = json.loads(pages['demo.html'].json_text)
assert len(records) == 9
for record, row in zip(records, examples.to_dict('records')):
    assert record['source_row'] == row['source_row']
    assert record['patient'] == row['subject#']
    np.testing.assert_allclose([record['actual'], record['predicted'], record['error']],
                               [row['actual_motor_UPDRS'], row['Neural network'], row['network_absolute_error']])
    assert list(record['features']) == s['features']
    np.testing.assert_allclose(list(record['features'].values()), df.loc[record['source_row'], s['features']].to_numpy(dtype=float))
print(f'PASS: {len(cells)} executed code cells, 7 figures, all metrics independently recomputed, no patient overlap, training-only scaler, 9 truthful demo records, and all local page links.')
