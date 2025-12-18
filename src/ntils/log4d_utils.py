import csv
from collections import OrderedDict

def convert_to_csv(logfile):
    """
    Convert a log4d logfile (Log for Delphi) to a CSV file

    ### Example
    In Delphi code, you may add a log linke this:
    ```Delphi
    Log('MyLogFile').debug(['n', n, 'coef', FCoefs[n]]);
    ```
    The log file will contain lines like this:
    #### MyLogFile.log.txt
    ```txt
    Debug	29166.5	n	0	coef	0.00157381
    Debug	29166.6	n	1	coef	0.00192405
    Debug	29166.6	n	2	coef	0.0026874
    ```
    When passed to this function, it becomes like this:
    #### MyLogFile.log.txt.csv
    ```csv
    Debug,n,coef
    29166.5,0,0.00157381
    29166.6,1,0.00192405
    29166.6,2,0.0026874
    ```
    """
    csvfile = f"{logfile}.csv"

    # First pass: collect all unique keys
    unique_keys = OrderedDict()
    with open(logfile, 'r') as f:
        for line in f:
            line = line.replace("ï»¿", "")
            parts = line.strip().split('\t')
            i = 0
            while i < len(parts):
                if i + 1 < len(parts):
                    key = parts[i]
                    value = parts[i + 1]
                    if key not in unique_keys:
                        unique_keys[key] = None
                i += 2

    fieldnames = list(unique_keys.keys())

    # Second pass: parse and write CSV
    with open(logfile, 'r') as fin, open(csvfile, 'w', newline='') as fout:
        writer = csv.DictWriter(fout, fieldnames=fieldnames)
        writer.writeheader()
        for line in fin:
            line = line.replace("ï»¿", "")
            parts = line.strip().split('\t')
            row = {key: '' for key in fieldnames}
            i = 0
            while i < len(parts):
                if i + 1 < len(parts):
                    key = parts[i]
                    value = parts[i + 1]
                    row[key] = value
                i += 2
            writer.writerow(row)

    print(f'CSV file written to: {csvfile}')
    return csvfile