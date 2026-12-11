// Explore saved notebook predictions. This does not perform new model inference.
const records = JSON.parse(document.getElementById('saved-examples').textContent);
const chooser = document.getElementById('patient-select');
function showRecording() {
  const row = records[Number(chooser.value)];
  const readout = document.getElementById('prediction-readout');
  readout.replaceChildren();
  for (const [label, value] of [['Actual score', row.actual], ['Network prediction', row.predicted], ['Absolute error', row.error]]) {
    const p = document.createElement('p');
    const number = document.createElement('strong');
    number.textContent = value.toFixed(3);
    const caption = document.createElement('span');
    caption.textContent = label + ' (points)';
    p.append(number, caption);
    readout.append(p);
  }
  const table = document.createElement('table');
  const caption = table.createCaption();
  caption.textContent = 'Original, unscaled voice measurements for patient ' + row.patient;
  const head = table.createTHead().insertRow();
  for (const label of ['Acoustic feature', 'Value']) {
    const th = document.createElement('th');
    th.scope = 'col';
    th.textContent = label;
    head.append(th);
  }
  const body = table.createTBody();
  for (const [feature, value] of Object.entries(row.features)) {
    const tr = body.insertRow();
    const th = document.createElement('th');
    th.scope = 'row';
    th.textContent = feature;
    tr.append(th);
    tr.insertCell().textContent = String(value);
  }
  document.getElementById('feature-readout').replaceChildren(table);
}
chooser.addEventListener('change', showRecording);
showRecording();
