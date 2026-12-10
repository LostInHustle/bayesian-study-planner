# Bayesian Study Planner

The program takes an exam date, the student's mastery and current stress, and the difficulty of 3 concepts. The Bayes net gives the probabilities of exam performance and stress. I use these to choose between 5 hours of study, 1 hour of study and rest for each day before the exam.

## Project and bug status

The planner uses 10 Bayesian network variables with handcrafted conditional probability tables. It accepts either an overall mastery rating or three concept ratings, then uses pgmpy's Variable Elimination to score the three actions. The demo shows different concept difficulties producing different actions. The automated tests check stress and mastery, and a live Google Calendar test verified previewing, creating, moving and removing study sessions. [Model and demo results](MODEL.md) · [Live Calendar test](#live-verification-checkpoint)

### Known issues and limits

The documented checks found no functional bugs. The pinned pgmpy version can emit a `FutureWarning` about `StructureScore` at startup. Planning, the demo and the automated tests complete successfully.

Each run covers one exam and three concepts. It scores each day independently using the mastery and current stress supplied for that run. Google Calendar identifies a plan by exam name and date. Changing either starts a separate plan, so the earlier sessions remain on the calendar.

## Getting started

The program uses Python 3.11 or later and pgmpy. To run it, use the following commands from this folder.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
study-planner demo
```

`study-planner demo` prints the 3 scores and the action for each day. The probabilities are printed when there are 7, 6 and 2 days left, since those are the first days in each Days Until Exam state.

I used the same exam date in all 3 cases. In cases 1 and 2, mastery is low and I change the number of hard concepts from 3 to 1. In case 3, mastery is high and all 3 concepts are easy. The results are in [MODEL.md](MODEL.md), along with the variables and my reasons for choosing the numbers. To print the full tables, run `study-planner cpts`. `study-planner --version` prints the installed version.

## Use your own exam date

```sh
study-planner plan --exam-name 'AI final' --exam-date 2027-01-11 \
  --mastery low --difficulty hard hard easy --stress high --probabilities
```

Change `--exam-date` to your exam date and put one `easy` or `hard` after `--difficulty` for each of the 3 concepts. In the example, the first two concepts are hard and the third is easy.

Use `--mastery low`, `--mastery medium` or `--mastery high` for a single rating across the exam. For separate ratings, use `--concept-mastery` followed by three levels in the same order as `--difficulty`. For example, `--concept-mastery low high high` with `--difficulty hard hard easy` gives an overall mastery of medium. The planner shows both the concept ratings and the overall level. [Mastery calculation](MODEL.md#mastery-input)

Use `--stress low`, `--stress medium` or `--stress high` to enter how stressed you feel before studying. The planner uses `medium` by default and applies the rating to each day in the run. Rerun with a new rating when your stress changes. This option also works with `--google`.

The program uses 09:00 to 20:00 in `America/Vancouver` for the study hours. With `--window 10:00 17:00` it uses 10:00 to 17:00 instead. To change the time zone, use `--timezone`. The local run assumes these hours are free on each day through the day before the exam.

## Run the automated tests

Run the suite from the project folder with the virtual environment active. A passing run ends with `OK`.

```sh
python -m unittest discover -s tests -v
```

### Test the effect of current stress

The test fixes the planning time at 08:00 on January 4, 2027 in `America/Vancouver`, seven days before the January 11 exam. The student has low mastery and concept difficulties of `hard easy easy`. The calendar is empty and the study window is 09:00 to 20:00. Current stress is the only input that varies. [Test source](tests/test_current_stress.py)

| Current stress | Rest utility | Light utility | Focused utility | Chosen action           |
| -------------- | -----------: | ------------: | --------------: | ----------------------- |
| Low            |        41.12 |         45.20 |           46.40 | Focused study (5 hours) |
| Medium         |        40.70 |         43.50 |           43.00 | Light review (1 hour)   |
| High           |        38.63 |         36.75 |           32.25 | Rest (0 hours)          |

The test passes when all three actions fit, every expected utility matches to two decimal places, and the planner selects the listed action for each stress level.

### Reproduce the mastery profiles

The mastery test uses the same fixed planning time, exam date and open study window. It holds current stress at medium and difficulties at `hard hard easy`. It checks the overall mastery, the three utility scores to two decimal places, and the selected action. Each profile must produce the same plan as its equivalent `--mastery` command. The suite also checks that mastery averages of 0.5 and 1.5 round to medium and high respectively. [Test source](tests/test_concept_mastery.py)

To see both profiles in Terminal, run these commands from the project folder with the virtual environment active. They set the exam eight days ahead, so the `(7 days left)` row uses tomorrow's full study window in `America/Vancouver`.

```sh
exam_date=$(python - <<'PY'
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

today = datetime.now(ZoneInfo("America/Vancouver")).date()
print(today + timedelta(days=8))
PY
)

study-planner plan --exam-date "$exam_date" \
  --difficulty hard hard easy --stress medium --concept-mastery low high high
study-planner plan --exam-date "$exam_date" \
  --difficulty hard hard easy --stress medium --concept-mastery high high low
```

| Concept mastery | Weighted average | Overall mastery | Rest utility | Light utility | Focused utility | Chosen action           |
| --------------- | ---------------: | --------------- | -----------: | ------------: | --------------: | ----------------------- |
| `low high high` |             1.20 | Medium          |        51.70 |         56.50 |           65.00 | Focused study (5 hours) |
| `high high low` |             1.60 | High            |        73.70 |         78.50 |           77.00 | Light review (1 hour)   |

## Use Google Calendar

First run `python -m pip install -e '.[google]'`. In Google Cloud, enable the Calendar API and set up the OAuth consent screen. Add `https://www.googleapis.com/auth/calendar.events` under Data Access. For a personal Google account, set the audience to External and add your account as a test user while the app is in testing.

Create a Desktop app OAuth client. Save the downloaded file as `credentials.json` in this folder. The first Calendar run opens the browser to sign in and saves `token.json`. Both files are ignored by Git. If the token is revoked, remove `token.json` so the next run opens the sign-in page again. See [Google's Python quickstart](https://developers.google.com/workspace/calendar/api/quickstart/python) and [list of scopes](https://developers.google.com/workspace/calendar/api/auth).

```sh
study-planner plan --exam-name 'AI final' --exam-date 2027-01-11 \
  --mastery low --difficulty hard hard easy --google
```

This reads the primary calendar and prints when the sessions would be. For example, if there is only 1 hour free on Tuesday, the 5 hour score is still printed and the choice is between light study and rest. Add `--apply` to save the sessions. A second run with the same exam name and date can move a session that has yet to start. If the program now chooses rest, it removes that session.

Use `--calendar-id ID` if you want to use another calendar you can edit. If the exam is on that calendar, you can give `--exam-event EVENT_ID` in place of `--exam-date`. Use the event's `id` from the [Calendar Events List API](https://developers.google.com/workspace/calendar/api/v3/reference/events/list). The program uses the name from the event unless you give it one using `--exam-name`.

### Live verification checkpoint

On December 1, 2026, I verified OAuth sign-in and ran the planner against a dedicated Google Calendar with a sample exam on December 9. The preview read the calendar and printed the plan. Applying it created one session per day from December 1–8. Starting the study window an hour later moved all seven future sessions and kept the same eight event IDs. Changing to high mastery and three easy concepts made rest win and removed the seven future sessions. The December 1 session had already started, so the planner skipped it.

## Code organisation

| File                                                                 | Feature or evidence                                                                                                                          |
| -------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| [study_planner/**main**.py](study_planner/__main__.py)               | Handles exam date or Calendar event, concept difficulty, mastery and stress inputs. Runs `plan`, `demo` and `cpts` and displays the results. |
| [study_planner/model.py](study_planner/model.py)                     | Combines concept mastery ratings, defines the 10 variables and their CPTs, and validates the Bayesian network.                               |
| [study_planner/decision.py](study_planner/decision.py)               | Queries exam performance and predicted stress for each action and computes its expected utility.                                             |
| [study_planner/schedule.py](study_planner/schedule.py)               | Finds open study blocks and chooses the highest-utility action that fits each day.                                                           |
| [study_planner/google_calendar.py](study_planner/google_calendar.py) | Signs in with OAuth, reads exam events and availability, and creates, updates or removes study sessions.                                     |
| [tests/test_current_stress.py](tests/test_current_stress.py)         | Holds difficulty and mastery fixed to check how stress changes the scores and winning action.                                                |
| [tests/test_concept_mastery.py](tests/test_concept_mastery.py)       | Verifies the two seven-day profiles through the CLI, checks equivalence to overall mastery, and tests midpoint rounding.                     |
| [MODEL.md](MODEL.md)                                                 | Contains the Bayes net diagram, variable definitions, CPT assumptions, inference query, utility calculation and original demo results.       |
| [pyproject.toml](pyproject.toml)                                     | Defines the Python requirements, dependencies, optional Calendar support and `study-planner` command.                                        |
