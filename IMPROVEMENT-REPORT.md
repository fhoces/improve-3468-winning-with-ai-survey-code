# Improvement report: Winning With AI (MIT Sloan Management Review and BCG, 2019)

| | |
|---|---|
| Study | Winning With AI: Pioneers Combine Strategy, Organizational Behavior, and Technology |
| Authors | Sam Ransbotham, Shervin Khodabandeh, Ronny Fehling, Burt LaFountain and David Kiron, 2019 |
| Version used | October 2019 research report (reprint 61180), MIT Sloan Management Review and Boston Consulting Group, PDF linked from https://sloanreview.mit.edu/projects/winning-with-ai/ (27 pages) |
| Census score before | 3 of 7: method described (a survey stated as the one step, with the sample, the answer categories and the exclusions unprinted); survey answers not published |
| Census score after | 4 of 7: code for the chain to the main result, written from the report; mark "our code, never run on the authors' data" |
| Date | 29 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 3.45 dollars at API list prices: 1.79 for the searches, the code and its checks and 1.66 for the second check and this repository |

## 1. Summary
The main result, chosen by the census project because the authors name none, is that seven out of ten companies surveyed report minimal or no impact from AI so far (executive summary, page 1; 2,555 respondents in 97 countries, page 3). The authors published no code and no survey answers, and the report prints no answer scale for its impact questions. This repository adds Python code that goes from respondent records to the share reporting minimal or no impact, with every choice the report leaves open, the answer scale included, as a named switch; it has been tested on made-up files only, so it gives no number of the study.

## 2. What the authors published
The report, with one sentence on how business impact was assessed (About the Research, page 3), the names of the four impact items in Figure 4 (page 8) and a short description of the survey (page 3) and of a separate survey of 300 Chinese executives (page 5). No questionnaire, no answer scale, no topline, no crosstab and no respondent file. Searched on 29 December 2026: GitHub repositories (two results with the same words in the title, neither related: an event repository of 2024 and a web-app project); DataCite (nothing). Earlier searches by the census project on 23 December 2026 (the report's pages, the publisher's shop page, Zenodo, Hugging Face, a web search) found nothing either; OSF and Harvard Dataverse refused the script and openICPSR returned a server error.

## 3. What was improved
`code/impact.py` and `code/run_all.py` hold the chain. The code reads one respondent file, keeps the global survey, applies the completion filter if asked, keeps one record per organization if asked, maps the answer codes of the impact items to a scale, takes the larger of the cost and revenue items, marks a record as minimal or no impact when that larger item is at most minimal, chooses the response base, computes the share (weighted if asked) and rounds it to a count out of 10, as page 1 prints it. It writes the counts at each step, the unrounded share and the count out of 10.

`code/settings.json` holds every choice, with its page in the report, and the names of the columns. The real file's column names, answer codes and scale are not known; they are mapped there.

`test/` holds a file of 12 made-up respondents with results computed by hand for the default and for each of eight switches, a generator of a made-up file shaped as the report describes the survey (2,555 global respondents in four maturity groups of 20, 30, 18 and 32 percent, page 3, and 300 respondents of the China survey, page 5, with partial respondents, blank answers, a don't-know code, several respondents of one organization and a weight column), a second implementation of the share written apart, the tests and the planted errors.

The structure (settings file, reader, tests) starts from the census project's earlier code for the 2017 report of the same series, https://github.com/fhoces/improve-2466-reshaping-business-ai-survey-code. The step that makes the number is new.

## 4. How it was checked
- The hand-computed file: the code gives the hand results to six decimals under the default and under each of eight switches (9 checks).
- A second implementation, written apart in the tests with a different library, gives the same share as the code on the made-up file under all 192 combinations of the switches (largest gap below one ten-billionth of a percentage point).
- The full command stops with a clear message when the file or a column is missing (2 checks).
- Six errors are planted one at a time in copies of the code (the China survey kept, the smaller item deciding instead of the larger, weights ignored, weights applied when off, one record per organization keyed on the respondent, don't know counted as no impact). The hand-computed tests catch all six.
- A run from a clean copy regenerated the made-up file byte for byte and gave identical output files.
- In all, 20 of 20 checks passed.
- A second check by a new agent wrote its own code from the frozen note and the report before reading ours, and got the same share on the made-up file under the default and under each single switch. It planted three more errors (a smaller base, the first answered item deciding, a weighted numerator over an unweighted base); all three were caught. It added two unstated readings to the list of choices; no number moved.

## 5. What it does not do
It gives no number of the study: the survey answers are private, and made-up data never count. The answer scale of the impact items is an assumption (five answers from none to very significant, plus don't know); on the day the real file is run, the scale and the answers that count as minimal must be read from the questionnaire and set in the settings file. It does not compute the other two shares of the same paragraph (fewer than 2 out of 5 with business gains among the 90 percent with some investment, 3 out of 5 among those with significant investment): the questions on investment and their thresholds are not described. It does not rebuild the four maturity groups. On the day the real file is run, the first checks are the count of global respondents (2,555, page 3) and the maturity shares of page 3.

## 6. Choices the paper does not state
- Answer scale and the answers that count as minimal or no impact: none and minimal on an assumed five-point scale (default). No scale is printed.
- Items: past cost and past revenue impact (default), because page 1 says "so far"; or past and expected impact, because page 3 says "reported and predicted".
- How the items combine: a record shows impact when either item is above minimal (default), from "cost reduction and/or revenue generation" (page 3); or one item only.
- Response base: respondents with at least one answered item (default), or all respondents, where a respondent with no answer stays in the base and is not counted as minimal or no impact. A third reading, a respondent with no answer counted as no impact (page 1 says 90 percent of companies made some investment in AI), is not built.
- Which question: the past cost and past revenue items. This is our reading: page 9 prints a different share for the whole population, 65 percent "not yet seeing value", so the report uses more than one measure of impact.
- Survey: the global survey only (default), or with the separate China survey of 300.
- Sample filter: all respondents (default) or complete respondents only.
- Unit: each respondent counts once (default), or one respondent per organization.
- Weights: none (default). No weighting is stated.
- Order of steps: survey, completion filter, one record per organization, response base.
- The full list with the place of each choice is in `out/choices.tsv`.

## 7. How to get the data
The survey answers are held by MIT Sloan Management Review and Boston Consulting Group. They are not published, and the report says nothing about access. This repository obtained nothing and holds no data. The made-up file is written by `test/make_fake.py`.

## 8. How to run it
Python 3 (tested with 3.11; the code needs only the standard library, the tests also need pandas and numpy).
`python3 test/make_fake.py inputs/respondents.csv` writes the made-up file. `python3 code/run_all.py inputs out/made-up-run` runs the chain on it. `python3 test/run_tests.py inputs/respondents.csv out/checks.txt` runs every test. On the real file, set the column names, answer codes and scale in `code/settings.json` first.

## 9. Files
- `code/`: the chain (`impact.py`, `run_all.py`) and the settings file.
- `test/`: the hand-computed file and its expected results, the generator of the made-up file, the second implementation, the planted errors and the test runner.
- `out/`: the record of checks, the list of choices and the run on the made-up file.
- `inputs/SOURCES.tsv`: what was read and obtained.
