"""Reproduce a published mCRC site's data-dictionary audit, using Python 3 stdlib.

Usage: python3 zhongshan_site_audit.py SOURCE.docx
An official Europe PMC supplementaryFiles ZIP containing the DOCX also works.
Only aggregate counts, public column names, source checksum and paper comparisons
are written to stdout. No patient-level records or outcomes are written.
"""
import argparse
from collections import Counter
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

DOCX = "12885_2020_7516_MOESM1_ESM.docx"
SHA256 = "8d71ce0f1ff8a7f050d5a5795688f9b2559a3910204cc7fa6243bc8b27c4fddc"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
HEADERS = ["No.", "Primary site", "Mutation in tissue", "Mutation in plasma",
           "Mutational hotspot", "Metastatic sites"]
# Published baseline Table 1, denominator 126 (https://doi.org/10.1186/s12885-020-07516-7).
PAPER_COUNTS = {"liver": 98, "lymph node": 79, "lung": 51, "peritoneum": 18,
                "bone": 13, "one listed site": 46, "multiple listed sites": 80}


def read_document(path):
    data = path.read_bytes()
    with ZipFile(BytesIO(data)) as archive:
        if DOCX in archive.namelist():
            data = archive.read(DOCX)
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError("Unexpected source file revision. Verify against the official supplement.")
    with ZipFile(BytesIO(data)) as document:
        return ET.fromstring(document.read("word/document.xml"))


def cell_text(cell):
    return "".join(element.text or "" for element in cell.iter(W + "t")).strip()


def continued(cell):
    merge = cell.find(W + "tcPr/" + W + "vMerge")
    return merge is not None and merge.get(W + "val", "continue") == "continue"


def audit(path):
    tables = []
    for table in read_document(path).iter(W + "tbl"):
        rows = table.findall(W + "tr")
        if rows and [cell_text(c) for c in rows[0].findall(W + "tc")] == HEADERS:
            tables.append(rows[1:])
    if len(tables) != 1:
        raise ValueError("Expected one table matching the supplementary Table 4 headers.")
    records = tables[0]
    participants = set()
    sites = Counter()
    count_distribution = Counter()
    liver_groups = Counter()
    continuations = 0
    for row in records:
        cells = row.findall(W + "tc")
        if len(cells) != len(HEADERS):
            raise ValueError("Unexpected number of physical cells.")
        participant, site_cell = cell_text(cells[0]), cell_text(cells[-1])
        if not participant:
            if not (participants and continued(cells[0]) and continued(cells[-1]) and not site_cell):
                raise ValueError("Unresolved Word row without a matching patient and site merge.")
            continuations += 1
            continue
        if participant in participants or not site_cell:
            raise ValueError("Repeated nonempty ID or missing site on a participant row.")
        participants.add(participant)
        labels = {s.strip() for s in re.split(r"[,，;、+]", site_cell.lower()) if s.strip()}
        sites.update(labels)
        count_distribution[len(labels)] += 1
        if "live" in labels:
            group = "ambiguous spelling"
        elif labels == {"liver"}:
            group = "liver only"
        elif "liver" in labels:
            group = "liver plus another label"
        else:
            group = "no literal liver label"
        liver_groups[group] += 1
    if len(participants) != 126 or len(records) != len(participants) + continuations:
        raise ValueError("Source denominator does not reconcile.")
    literal = dict(sites)
    literal["one listed site"] = count_distribution[1]
    literal["multiple listed sites"] = len(participants) - count_distribution[1]
    return {
        "source_doi": "10.1186/s12885-020-07516-7", "source_docx": DOCX,
        "source_docx_sha256": SHA256, "table": "Supplemental Table 4",
        "actual_headers": HEADERS, "physical_rows_excluding_header": len(records),
        "blank_id_and_site_rows_confirmed_vertical_merge_continuations": continuations,
        "unique_subjects_with_listed_sites": len(participants),
        "count_of_distinct_literal_site_labels": dict(sorted(count_distribution.items())),
        "liver_pattern_literal_with_spelling_flag": dict(sorted(liver_groups.items())),
        "supplement_and_article_counts": {
            key: {"supplement_literal": literal[key], "article_table_1": count}
            for key, count in PAPER_COUNTS.items()
        },
        "ambiguous_site_label_appears_in_subjects": sites["live"],
        "individual_serum_LDH_in_released_table": False,
        "local_LDH_ULN_in_released_table": False,
        "individual_PFS_duration_and_event_in_released_table": False
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    print(json.dumps(audit(parser.parse_args().source), indent=2, ensure_ascii=True))
