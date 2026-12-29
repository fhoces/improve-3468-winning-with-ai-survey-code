# Improvement of "Winning With AI" (Ransbotham, Khodabandeh, Fehling, LaFountain and Kiron)

MIT Sloan Management Review and The Boston Consulting Group, research report, October 2019.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the
report by the census project, that goes from survey respondent records to the share of respondents reporting minimal or no impact from AI so
far (seven in ten in the report), with tests on made-up files. It builds on the census project's code for an earlier report of the same series,
https://github.com/fhoces/improve-2466-reshaping-business-ai-survey-code. Everything is in `improved/`. It holds none of the authors'
materials and no data.

## Where to get the original materials

- **The report**: https://sloanreview.mit.edu/projects/winning-with-ai/ . The authors published no code and no data. Section 2 of the
  report lists the places searched.
- **The survey answers** (2,555 respondents in 97 countries, spring 2019): held by MIT Sloan Management Review and The Boston Consulting
  Group. The report names no way to obtain them.

## Running

Python 3 with its standard library only. From `improved/`:

    python3 test/make_fake.py inputs/respondents.csv              # the made-up file
    python3 code/run_all.py inputs out/made-up-run                # the chain on the made-up file
    python3 test/run_tests.py inputs/respondents.csv out/checks.txt   # every test, with planted errors

On the real file: set the column names, answer codes and scale in `code/settings.json`, then run the chain on its folder.
