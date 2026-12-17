# Sheet reference and schedule checker for drawing sets

**An independent proof of concept for InspectMind, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with InspectMind. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

InspectMind is an AI agent that checks construction drawings for errors before they go to permit.

## The problem I think you face

Many permit comments aren't about design at all. They're coordination errors across hundreds of sheets: a callout to a detail that was deleted, a sheet in the index that never made it into the set, a door tag with no schedule row, a wall rated 1 hour on the plans and 2 hours in the spec. Each one costs a resubmittal cycle, and they're exactly the kind of check a reviewer does by flipping between sheets.

## What this proof of concept does

- Parses detail callouts like 5/A-501 and checks that the sheet and the detail exist.
- Compares the sheet index with the sheets actually in the set, both ways.
- Checks door and window tags against their schedules, both ways.
- Flags items where the drawings and the spec give different values.

## How it works

```mermaid
flowchart TD
    S[Drawing set text: index, notes, tags, details] --> C[Parse callouts detail/sheet]
    C --> C1{Sheet exists?}
    C1 -->|no| E1[Callout to missing sheet]
    C1 -->|yes| C2{Detail exists on it?}
    C2 -->|no| E2[Callout to missing detail]
    S --> I[Index vs sheets in set]
    I --> E3[Missing or unindexed sheets]
    S --> T[Tags vs schedules]
    T --> E4[Unscheduled tags, unused rows]
    SP[Spec sections] --> V[Drawing values vs spec values]
    S --> V
    V --> E5[Conflicts]
    E1 --> R[Issue list by sheet]
    E2 --> R
    E3 --> R
    E4 --> R
    E5 --> R
```

## Architecture

```mermaid
flowchart LR
    PDF[Drawing set PDF] --> OCR[Text + title block extraction]
    SPEC[Project manual] --> PARSE[Spec value extraction]
    OCR --> CHK[checker.review]
    PARSE --> CHK
    CHK --> RPT[Pre-permit issue report]
    CHK --> LLM[AI review for design issues]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (5 passed)
```

## Demo output

```text
7 coordination issues before permit:

  A-101     callout 2/A-502 points to a sheet not in the set
  A-101     callout 5/A-501: A-501 has no detail 5
  A-101     door tag 104 has no row in the door schedule
  A-101     corridor wall fire rating: drawings say 1 HR, spec 09 21 16 says 2 HR
  A-701     in the set but not in the sheet index
  schedule  door schedule row 203 is not used on any plan
  schedule  window schedule row W3 is not used on any plan
```

## What's in the repo

| File | What it does |
|---|---|
| `checker.py` | Callout, index, schedule and spec checks |
| `data/drawing_set.json` | A small mock drawing set with seeded errors |
| `demo.py` | Runs the review and lists the issues by sheet |
| `tests/` | Tests for each kind of check |

## What I inferred, and the limits

I inferred this from InspectMind's public description of checking drawings before permit. I assumed text has already been pulled from the PDFs; the drawing set here is made up, and real callout formats vary by firm and need a wider parser.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
