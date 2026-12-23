# tupah

tupah is a command-line checker that scans .env files for duplicate keys and prints one line per problem.

Finds keys that are set twice in .env files, plus lines that are not KEY=value.

## Install

```sh
git clone https://github.com/tahuq/tupah
cd tupah
```

It needs Python 3.10 or newer and nothing else: the whole tool is `main.py`.

## Usage

```sh
python3 main.py sample.env
```

Pass several files at once, or `-` to read standard input. From your own code:

```python
from main import check

with open("sample.env", encoding="utf-8") as f:
    for line, message in check(f.read()):
        print(line, message)
```

## What it checks

- A key assigned a second time; the report names the line of the first assignment.
- Lines that are not comments, blank, or KEY=value (an optional `export ` prefix is accepted).
- Key names are compared exactly, so `PORT` and `port` are different keys, as most loaders treat them.

## Options

| Option | Effect |
|---|---|
| `--json` | print one JSON object per finding |
| `--quiet` | print nothing; only set the exit status |
| `--max N` | stop after N findings |

## Example

Running it on the `sample.env` file in this repository prints:

```text
sample.env:5: duplicate key PORT (first set on line 2)
sample.env:6: line is not KEY=value
sample.env:7: duplicate key LOG_LEVEL (first set on line 4)
```

## Exit status

`0` when nothing is found, `1` when there are findings, `2` when a file cannot be read.

## Use in CI

Run `python3 main.py <files>` as a build step. The job fails when tupah finds duplicate keys in your .env files, and the log shows each file and line. Add `--json` if another tool reads the output.

## Design

- Findings are sorted by line, so two runs over the same input print the same report.
- Findings go to standard output and errors to standard error.
- No network access, no configuration file and no dependencies; flags only.

## FAQ

**Does it change my files?**
No. tupah only reads its input and never writes to it.

**Can it check many files at once?**
Yes. Pass them all on the command line; the exit status covers the whole run.

## Background

Most .env loaders let a later assignment silently override an earlier one, so a duplicate hides the value you meant. There is no single standard for .env syntax; quoting and `export` prefixes differ between loaders. Duplicates creep in when two branches each add the same setting near the end of the file. A shell `source` of the file and a library loader can disagree about which copy wins.

## Limitations

It does not expand `${VAR}` references or check quoting.

## License

MIT. See [LICENSE](LICENSE).
