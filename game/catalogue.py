import json
from pathlib import Path

def records():
    raw=json.loads(Path(__file__).with_name('catalogue.json').read_text())
    for category,table in raw.items():
        # Preserve duplicate/blank column labels in ordered arrays rather than a lossy dict.
        for row in table[1:]:
            from engine.economy import row as price_row
            yield category,str(row[0]),{'columns':table[0],'values':price_row(category,str(row[0]),row)}
