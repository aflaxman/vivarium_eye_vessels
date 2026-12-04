#!/bin/bash
# everything that follows from the files of out/: tables, fragments, charts, the rows for the caller, the report
cd "$(dirname "$0")"
./py.sh tables.py > /dev/null && ./py.sh pairs_tables.py > /dev/null && ./py.sh tracer_table.py > /dev/null && ./py.sh report_fragments.py && ./py.sh charts.py | tail -1 && ./py.sh structured_rows.py && ./py.sh build_report.py
