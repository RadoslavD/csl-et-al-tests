"""Run all processors or a subset. See README.md."""
import argparse
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import warnings

os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0, str(Path("pythonlibs").resolve()))
cases = "control custom-empty undefined standard-empty custom-xyz standard-xyz other-locale-term empty-terms".split()
files = [f"styles/{case}.csl" for case in cases]
engines = "js py pandoc typst java php".split()
commands = {"js": ["node", "check.cjs"], "php": ["php", "check.php"],
            "java": ["java", "-cp", "jars/*", "Check.java"]}


def external(engine):
    result = subprocess.run(commands[engine] + files, check=True, stdout=subprocess.PIPE,
                            text=True, encoding="utf-8")
    lines = result.stdout.splitlines()
    if len(lines) != len(files):
        raise RuntimeError(result.stdout)
    for line in lines:
        yield line.split("\t") if engine == "java" else json.loads(line)


def python_case(file):
    from citeproc import (CitationStylesStyle, CitationStylesBibliography, Citation,
                          CitationItem, formatter)
    from citeproc.source.json import CiteProcJSON
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        style = CitationStylesStyle(file, validate=True)
        data = CiteProcJSON(json.loads(Path("data/refs.json").read_text()))
        bib = CitationStylesBibliography(style, data, formatter.plain)
        cite = Citation([CitationItem("abc")])
        bib.register(cite)
        a = str(bib.cite(cite, lambda item: None))
        b = str(bib.bibliography()[0])
        return a, b, " | ".join(str(w.message).splitlines()[0] for w in caught)


def pandoc_case(file):
    import pypandoc
    cmd = [pypandoc.get_pandoc_path(), "--citeproc", "--bibliography=data/refs.json",
           "--csl=" + file, "-t", "plain", "data/example.md"]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if p.returncode:
        return "", "", p.stderr.strip()
    a, b = p.stdout.strip().split("\n\n")
    return a, b, p.stderr.strip()


def typst_case(file):
    import typst
    from lxml import html
    template = Path("data/example.typ").read_text()
    source = template.replace("refs.bib", "data/refs.bib").replace("../styles/standard-empty.csl", file)
    doc = html.fromstring(typst.compile(source.encode(), format="html", root=str(Path.cwd())))
    return (doc.xpath('//a[@role="doc-biblioref"]')[0].text_content(),
            doc.xpath('//section[@role="doc-bibliography"]//li')[0].text_content(), "")


def run(engine):
    if engine in commands:
        yield from external(engine)
    else:
        render = {"py": python_case, "typst": typst_case, "pandoc": pandoc_case}[engine]
        for file in files:
            try:
                yield render(file)
            except Exception as exc:
                yield "", "", str(exc)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=engines, nargs="+")
    selected = parser.parse_args().only or engines
    fields = ["processor", "case", "outcome", "citation", "bibliography", "diagnostic"]
    rows = []
    for engine in selected:
        for case, (a, b, message) in zip(cases, run(engine), strict=True):
            target = "Smith XYZ" if case.endswith("-xyz") else (
                "Smith et al." if case == "control" else "Smith")
            status = "PASS" if (a, b) == (target, "Smith et al.") else (
                "ERROR" if not a and not b and message else "DIFFERENT")
            rows.append([engine, case, status, a, b, " ".join(message.split())])
            print(f"{engine:7} {case:20} {status:10} {a} | {b}")
    with open("results.csv", "w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out)
        writer.writerows([fields] + rows)
    baseline = Path("reference/results.csv")
    if baseline.is_file():
        with baseline.open(encoding="utf-8", newline="") as stream:
            expected = [r[:5] for r in list(csv.reader(stream))[1:] if r[0] in selected]
        if sorted(expected) != sorted(r[:5] for r in rows):
            sys.exit("Differences found. Compare results.csv with reference/results.csv.")
        print(f"Matched {len(rows)} reference outcomes and rendered texts. Diagnostics may vary.")


if __name__ == "__main__":
    main()
