"""Report trial-level metadata coverage only. The GEO SOFT matrix is a gzip file."""
import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path


def audit(path):
    metadata = {}
    with gzip.open(path, 'rt') as stream:
        for row in csv.reader(stream, delimiter='\t'):
            if not row:
                continue
            if row[0] == '!series_matrix_table_begin':
                break
            if row[0] != '!Sample_characteristics_ch1':
                continue
            pairs = [item.partition(':') for item in row[1:]]
            keys = {key.strip() for key, sep, value in pairs if sep}
            if len(keys) != 1 or any(not sep for key, sep, value in pairs):
                raise ValueError('This audit expects a single characteristic per metadata row.')
            key = keys.pop()
            if key in metadata:
                raise ValueError('Duplicate sample characteristic row.')
            metadata[key] = [value.strip() for name, sep, value in pairs]
    lengths = {len(column) for column in metadata.values()}
    if len(lengths) != 1:
        raise ValueError('Sample characteristics have different lengths.')
    counts = Counter(metadata['study'])
    durations = metadata['progression-free survival first line (days)']
    status = metadata['progression']
    matched = Counter(study for study, days, event in zip(metadata['study'], durations, status)
                      if days.isdigit() and event in {'yes', 'no'})
    with path.open('rb') as binary:
        digest = hashlib.file_digest(binary, 'sha256').hexdigest()
    return {'record_type': 'samples', 'rows': lengths.pop(), 'trials': counts,
            'characteristics': list(metadata), 'numeric_days_and_yes_no_flag': matched,
            'progression_label_counts': Counter(status), 'gzip_sha256': digest}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('series_matrix', type=Path)
    print(json.dumps(audit(parser.parse_args().series_matrix), indent=2))
