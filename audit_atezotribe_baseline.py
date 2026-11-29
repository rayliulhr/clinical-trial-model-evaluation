"""Inspect the baseline fields in the AtezoTRIBE subset of Zenodo 15069069.

Usage: python3 audit_atezotribe_baseline.py metadata.tar.gz
Reads the source ID, BMI and sampling body site. Returns aggregate counts only.
"""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import tarfile

MEMBER = 'metadata/This_study_cohort1__ONCOBIOME_AtezoTRIBE.tsv'
EXPECTED = ('Name', 'Sample Source ID', 'Organism', 'Target Condition', 'Control',
            'Country', 'Body Site', 'Age', 'BMI', 'Disease', 'Sex', 'Tumor Staging AJCC',
            'Primary Tumor Location', 'Study name', 'Study condition')

def numeric_bmi(value):
    try:
        return math.isfinite(float(value)) and float(value) > 0
    except (ValueError, TypeError):
        return False

def audit(path):
    with tarfile.open(path) as archive:
        with archive.extractfile(MEMBER) as file:
            table = csv.DictReader(io.TextIOWrapper(file, encoding='utf-8-sig'), delimiter='\t')
            if tuple(table.fieldnames or ()) != EXPECTED:
                raise ValueError('The published schema changed. Inspect the new header before reading data.')
            rows = [(r['Sample Source ID'], r['BMI'], r['Body Site']) for r in table]
    return {
        'source_doi': '10.5281/zenodo.15069069',
        'archive_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        'inspected_member': MEMBER,
        'columns': EXPECTED,
        'rows': len(rows),
        'distinct_nonempty_sample_source_ids': len({i for i, _, _ in rows if i.strip()}),
        'positive_numeric_BMI_rows': sum(numeric_bmi(b) for _, b, _ in rows),
        'sampling_body_site': dict(Counter(s for _, _, s in rows)),
        'has_patient_level_metastatic_sites': False,
        'has_baseline_serum_LDH_and_ULN': False,
        'has_first_line_PFS_time_and_event': False,
    }

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.archive), indent=2))
