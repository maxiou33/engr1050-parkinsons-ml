"""Execute all cells in a fresh kernel and save only after successful completion."""
from pathlib import Path
import nbformat
from nbclient import NotebookClient

root = Path(__file__).resolve().parents[1]
path = root / 'parkinsons_motor_severity.ipynb'
notebook = nbformat.read(path, as_version=4)
NotebookClient(
    notebook, timeout=300, kernel_name='python3',
    resources={'metadata': {'path': str(root)}}
).execute()
nbformat.write(notebook, path)
print('All notebook cells executed successfully; outputs saved.')
