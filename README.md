# Hiding "et al." in citations while keeping it in the bibliography

Reproduction kit | 30 December 2026 | Radoslav Dejanović

Companion to [How to selectively and partially enable or disable “et al.” in Citation Style Language](https://radoslav.org/how_to_etal/).

## What worked?

For three authors (Smith, Jones and Brown), the target is **Smith** in the text and **Smith et al.** in the bibliography. Both lists are shortened to one name. Only the in-text marker should disappear.

| Processor tested | Empty custom term | Undefined custom term | Empty standard term |
|---|---|---|---|
| citeproc-js 2.4.63 | Yes | Error | Yes |
| citeproc-py 0.13.2 | Yes* | Yes* | Yes |
| citeproc 0.13 (Pandoc 3.9) | Yes | Yes | Yes |
| Hayagriva 0.10.1 (Typst 0.15.1) | Error | Error | Yes |
| citeproc-java 3.5.1 | Yes | Yes | Yes |
| citeproc-php 2.7.1 | Yes | Yes | Yes |
| **Target reached** | **5/6** | **4/6** | **6/6** |

*With validation enabled, citeproc-py reported a schema warning and continued rendering. Typst rejected unsupported styles when loading them. citeproc-js raised a TypeError during rendering when the custom term was missing.*

The most portable of these three approaches was to give the standard term "and others" an empty English translation and select it only in the citation macro. See styles/standard-empty.csl. This also affects any other use of the same term and form in that locale. Reserve it only if the style can spare it.

## Read the evidence without installing software

- Open reference/report.html in a browser for the complete results, including errors.
- reference/results.csv contains one row per processor and style. Codes js, py, pandoc, typst, java and php follow the order above. Empty output cells on ERROR mean rendering did not complete.
- reference/validation.csv records a separate check against the CSL 1.0.2 RELAX NG schema.
- The eight files under styles/ are standalone test fixtures. Some are deliberately invalid. They share a style ID, so use them as files rather than installing them together in a reference manager.

## Reproduce one processor in a few minutes

Extract the entire ZIP into a writable directory. Open a terminal in the folder containing run.py. Use Python 3.14 (64-bit) and pip. On systems where Python is called python3, substitute python3 throughout. Dependencies are installed locally. Internet access is needed for installation. No API keys, accounts or personal references are needed.

For citeproc-py alone, run:

    python -m pip install --target pythonlibs --only-binary=:all: citeproc-py==0.13.2 lxml==6.2.1
    python run.py --only py

Expect "Matched 8 reference outcomes and rendered texts." To run all processors after this quick test, use a fresh extraction for the full setup below.

## Reproduce the full comparison

Tested on 64-bit Windows with Python 3.14.11, Node.js 24.24.0, JDK 21.0.12, PHP CLI 8.3.38 and Composer 2. Use a terminal where python, node, npm, java, php and composer are available. Confirm that java -version selects the JDK 21 installation. PHP needs intl, mbstring, SimpleXML and JSON. Enable zip or install unzip. On Windows, use npm.cmd if PowerShell blocks npm.ps1.

Run these commands from the extracted directory:

    python -m pip install --target pythonlibs --only-binary=:all: -r requirements.txt
    npm ci --ignore-scripts --no-audit --no-fund
    python fetch_java.py
    composer install --no-scripts --no-plugins --no-interaction
    python run.py

If using a local Composer PHAR, replace composer with php followed by the path to composer.phar. The Java helper downloads seven JARs from Maven Central and checks their SHA-256 digests against java-lock.txt. Composer uses the local test styles in place of downloading the entire CSL style collection. Processor binaries are not included.

To run a subset, install only its dependencies and use, for example:

    python run.py --only js java php
    python run.py --only py pandoc typst

Node uses npm, Java uses fetch_java.py, PHP uses Composer. The Python requirements cover py, pandoc and typst. Pandoc uses the executable bundled with pypandoc_binary 1.17. Unset PYPANDOC_PANDOC if it points to another installation. Typst uses the typst 0.15.2 Python binding, which embeds Typst 0.15.1 and Citationberg 0.7.0. The Python binding version differs from the engine version. Availability of binary wheels varies by platform.

## Interpret your run

Each run replaces results.csv in the top-level directory. The supplied reference files remain untouched. A complete matching run ends with:

    Matched 48 reference outcomes and rendered texts. Diagnostics may vary.

This means all observations were reproduced, including the eight expected errors. PASS means both rendered strings met the target for that case. ERROR means the test did not return a pair of strings. DIFFERENT means it returned other text. Comparison checks the processor, case, outcome and both rendered strings. Error and warning wording can vary, so inspect diagnostics separately if debugging an error. Missing dependencies or mismatches can produce a nonzero exit status.

## Test design

All fixtures set et-al-min="3" and et-al-use-first="1" in both sections. Bibliography formatting always uses the default et-al term. The control confirms that truncation and the default marker work. The minimal styles isolate the marker, so the article's longer SmartCite demo has different formatting and thresholds.

| File under styles/ | What changes | Target in-text output |
|---|---|---|
| control.csl | Default et-al, no locale override | Smith et al. |
| custom-empty.csl | Define et-al-nope as an empty string | Smith |
| undefined.csl | Use et-al-nope without any locale block | Smith |
| standard-empty.csl | Redefine and others as an empty string | Smith |
| custom-xyz.csl | Define et-al-nope as XYZ | Smith XYZ |
| standard-xyz.csl | Redefine and others as XYZ | Smith XYZ |
| other-locale-term.csl | Use et-al-nope while defining only and others | Smith |
| empty-terms.csl | Leave an empty terms container | Smith |

The last two are diagnostic controls. An empty terms container introduces a second validation problem. Use undefined.csl to isolate the missing definition. The XYZ probes distinguish reading a supplied value from dropping the marker. In every case the target bibliography is "Smith et al.".

The JS, Python, PHP and Pandoc tests read data/refs.json. Java constructs the same item in Check.java. Typst uses data/refs.bib with the same authors plus unused book metadata. The runner compares plain text, trimming outer whitespace and extracting text from PHP and Typst HTML. It records concise diagnostics, including citeproc-py validation warnings. Tests cover English and this specific author list only.

## Optional independent checks

With Pandoc 3.9 on PATH, try a single style:

    pandoc data/example.md --citeproc --bibliography=data/refs.json --csl=styles/standard-empty.csl -t plain

Expect Smith, a blank line, then Smith et al. To test another case, change only the style path. The equivalent Typst template is data/example.typ.

For schema validation, obtain the [CSL schema v1.0.2](https://github.com/citation-style-language/schema/tree/v1.0.2/schemas/styles) with its included RNC files and [Jing 20220510](https://repo.maven.apache.org/maven2/org/relaxng/jing/20220510/). Replace the two paths below with the locations of those files:

    java -jar path/to/jing.jar -c path/to/schemas/styles/csl.rnc styles/standard-empty.csl

Repeat for each style. Exit status 0 indicates success. Only control, standard-empty and standard-xyz passed. The [CSL specification](https://docs.citationstyles.org/en/stable/specification.html#et-al) lists et-al and and others as the two permitted values. A processor may render a style even when the schema rejects it.

## Credits and scope

The unchanged [CSL US English locale](https://github.com/citation-style-language/locales/blob/master/locales-en-US.xml) in data/en.xml is dated 10 January 2026. Translators: Andrew Dunning, Sebastian Karcher, Rintze M. Zelle, Denis Meier and Brenton M. Wiernik. Distributed under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). The file retains its attribution. It is used by citeproc-js. Other processors use their own installed locale data.

These are observations for the releases listed above. For a useful comparison with newer releases, record the exact engine and wrapper versions and keep the original fixtures and reference results unchanged.
