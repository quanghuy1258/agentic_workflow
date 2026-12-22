---
name: research-workspace
description: Organize literature-based research in the agent's own folder (`Claude/`, `ChatGPT/` or `Gemini/`, as set by the project's AGENTS.md). It covers index.md as a catalogue of every paper with its read depth, notes as Markdown-cell Jupyter notebooks built from plain-text sources, sources/ for downloaded papers plus TO_DOWNLOAD.md for downloads that failed, experiments/ with numbered scripts and JSON results, and work/ for text dumps, and slide drafts for the weekly lab meeting and for research discussions, checked to fit the user's slides. Use it whenever the user adds papers, PDFs or slides, asks to read, summarize, compare or survey papers, wants research notes, a state of the art, or research gaps, asks for a small numerical experiment to check a claim, or needs a report or slides for a supervisor, a lab meeting or a research discussion, even if they never mention folders or notebooks.
---

# Research workspace

The workspace keeps research reusable across sessions. Papers are read once and catalogued, so later questions are answered from local files instead of new web searches. Each claim is tagged with how well it was checked. Notes come in a format the user finds easy to read. If the `session-handoff` skill is available, log the work there as well.

## Layout

The workspace is your own folder, as set by the project's `AGENTS.md`: `Claude/` for Claude models, `ChatGPT/` for GPT models, `Gemini/` for Gemini models. Below, `<folder>` means your own folder.

```
<folder>/                    # the workspace; the only place you write
├── index.md                 # catalogue: every material, its gist, topic, and how deeply it was read
├── notes/                   # the user-facing notes: *.ipynb made only of Markdown cells
├── sources/                 # papers you downloaded (arXiv_<id>.pdf, ...)
│   └── TO_DOWNLOAD.md       # what could not be downloaded, so the user fetches it
├── experiments/             # eN_<name>.py + eN_<name>_results.json
└── work/
    ├── pdf_text/            # text dumps of PDFs (the user's and downloaded ones)
    └── nb_src/              # plain-text sources of the notes
```

Create folders only when they are first needed. The user's own files stay where they are and are read-only. Catalogue them in `index.md`, and never move or copy them into the workspace.

## Evidence tags

Tag every factual claim in notes, because the user will repeat these claims to a supervisor and needs to know which ones are solid. Meeting drafts carry no tags: the user deletes them, and they would distort the slide check. The tags stay in the notes the draft is based on.

| Tag | Meaning |
|---|---|
| **[PDF]** | checked in the paper's text (give section, theorem or table) |
| **[abs]** | from an abstract or search snippet only |
| **[computed, EN]** | produced by experiment EN in this workspace |
| **(memory)** | background knowledge, not re-checked |
| **[hypothesis]** | your conjecture |

Small simulations are evidence, not proof. State the sizes tested.

## Adding material

1. Extract the text with this skill's bundled script (`scripts/` next to this file): `python skills/research-workspace/scripts/pdf_to_text.py <pdf> <folder>/work/pdf_text/`. It checks that the file really is a PDF and reports the page count.
   - For `.pptx`, read `ppt/slides/slideN.xml` from the zip. Equations are stored as OMML and are lost in plain-text extraction, so say so if they matter.
2. Add a row to `index.md`: file, source (authors, venue, arXiv ID/DOI), one-line gist, topic, and **read depth** (first page / abstract / sections read / full). Raise the read depth whenever more of the paper is read. Read depth is what tells a later session whether a claim can be trusted without rereading.
3. Read the local material before searching the web.

## Downloading

- For arXiv, fetch `https://arxiv.org/pdf/<id>` into `<folder>/sources/arXiv_<id>.pdf`.
- Check that the first bytes are `%PDF`. Publishers and ePrint often return an HTML page instead, and that counts as a failed download.
- If a download fails (paywall, HTML, error), add a row to `sources/TO_DOWNLOAD.md` with the item, the link, why it is needed, and the date. The user downloads it by hand.
- When the user says it is downloaded, find the file, verify it, mark the row **DONE** with the date, upgrade any **[abs]** claims that the PDF now confirms, and update `index.md`.

## Notes as notebooks

The user reads notes as Jupyter notebooks. Plain text is easier to edit, so:

1. Write `<folder>/work/nb_src/<NAME>.txt`. Separate cells with a line containing only `%%%`. Each cell is Markdown.
2. Build and validate with the bundled script: `python skills/research-workspace/scripts/make_nb.py <folder>/work/nb_src/<NAME>.txt <folder>/notes/<NAME>.ipynb`. It needs `nbformat`.
3. To change a note, edit the `.txt` and rebuild. Don't edit the `.ipynb` by hand.

Write notes in the user's language. Start with a short header: the question, the method (local first or searched), and the meaning of the tags. Name notes by topic (`D3_state_of_the_art`, `GAPS_research_gaps`). For a meeting, see "Meeting drafts".

## Experiments

- `<folder>/experiments/eN_<short_name>.py` writes `<folder>/experiments/eN_<short_name>_results.json`, with parameters, seeds and results, so that numbers can be quoted without rerunning.
- Keep them small: seconds to minutes on a laptop. Number them in order, and use `eNb` for a follow-up run of the same idea.
- Quote results in notes as **[computed, EN]** with the sizes tested.

## Meeting drafts (lab meeting, research discussion)

The user builds every slide deck by hand. Give only a notebook draft, never a `.pptx`: one Markdown cell is one slide. Write in the user's plain slide style, so that the text pastes straight in: plain text, no bold or symbols, `-` and `+` as markers, indentation by 4 spaces or 1 tab. Write drafts in English, the language of the user's slides, even when notes use another language.

Read only inside the project folder (the folder that holds `AGENTS.md`).

### Inputs

1. the user's own notes in the project folder, such as a weekly notebook;
2. the `session-handoff` log and STATUS;
3. pilot plans (`<folder>/pilot/`);
4. this workspace's notes and experiments;
5. the previous draft (see each kind below);
6. results the user brought into the folder from other machines (for example, HPC). Results left elsewhere are not read: ask the user to bring them in.

### Steps

1. **Gather** the inputs for the time window of the kind.
   Done when every input in the window has been read, or is known to be missing.
2. **Sort** the material (see each kind below).
   Done when every item sits in exactly one bin (lab meeting), or the questions with something new are chosen (research discussion).
3. **Write** each file of the kind (two for a lab meeting, one for a research discussion): `<folder>/work/nb_src/<NAME>.txt`, built as in "Notes as notebooks".
   Done when every notebook builds.
4. **Check** every notebook with the bundled script: `python skills/research-workspace/scripts/check_slides.py <folder>/notes/<NAME>.ipynb`. How it measures is explained at the top of the script. Until it passes:
   - shorten the wording first;
   - if a slide is still over, move whole items to the next cell (see each kind below for how a cell continues);
   - never delete an item to make it fit. In the lab file, an item not worth presenting moves to the Appendix.

   Done when the script passes on every notebook.
5. **Hand over** the paths, and say what was shortened, split or moved.
   Done when the user has the paths and that list.

Plan for the space while writing: each line of a cell is one paragraph on the slide, and a slide holds about 10 one-line paragraphs.

Tables are evidence of work done, so they go with the item they prove. Use as few rows and columns as possible. Write them as Markdown tables at the end of the cell; the user inserts them wherever the slide has room.

### Lab meeting (weekly)

Two files a week, both named by the Monday of the meeting week:
- `notes/BRIEF_<Monday>_lab.ipynb`: the slides, then the appendix;
- `notes/BRIEF_<Monday>_backlog.ipynb`: last week's backlog copied, with finished items removed and new items added. Copy it even when nothing changed.

The backlog uses the same title as the slides. Each item is a `+` line, with its status on the indented line below it, in the user's words:

```
# Progress – <Mon DD, YYYY>
- <Project>:
    + <item>
        <status>: <detail>
```

A long backlog continues in the next cell, which repeats the `- <Project>:` line. In the first week, with no backlog to copy, collect the open items from STATUS and the log, and have the user approve the list before writing it.

Never edit an older week's files: the series is the user's record of their progress.

Time window: the previous Monday to Sunday. After a skipped meeting, start from the Monday of the latest `BRIEF_*_lab`. If there is none, ask the user where to start. The previous draft is last week's two files.

Sort every item into exactly one bin:

| Bin | Holds | Write |
|---|---|---|
| Work Done Last Week | work done in the window | what was done, the result, what it means; for a failure, why; tables as evidence |
| Work Planned This Week | the next steps from the log, STATUS or pilot plans | the proposed fix and its steps |
| Blocking Points | only what the user cannot solve alone and needs the supervisor for | `[None]` if empty |
| Appendix | things about the project to remember, not presented | short entries; never housekeeping of the agent or its tools, which stays in STATUS |

Scientific issues, failed experiments included, go to Done or Planned, never to Blocking.

Cells:

```
# Progress – <Mon DD, YYYY>
<Bin name>:
- <Project>:
    + <item>
```

- Cells follow the order of the bins in the table. The first body line is the bin name; an empty Blocking slide reads `Blocking Points: [None]`.
- Keep the `- <Project>:` line in every cell, the Appendix included, so the user can merge projects. Take the name from last week's file; ask the first time.
- A bin longer than one slide continues in the next cell under the same bin name.

### Research discussion

One project in depth, held when needed, not weekly. File: `notes/BRIEF_<date>_discussion.ipynb`, where the date is the meeting date. Time window: since the previous discussion. There is no backlog file.

The previous draft is the latest `BRIEF_*_discussion` plus the `.pptx` the user sends back with the supervisor's decisions on its Feedback slide. Read only that file (extract it as in "Adding material"). Those decisions are the starting point.

Question List, a starting point: make the questions specific to the project, and add or drop questions as the work needs:
1. What is the problem?
2. How is it solved? What is the current baseline?
3. Experiments, datasets, results.
4. Why is it bad? Limitations.
5. Research question.
6. How can we solve it? Proposals.
7. Main contributions.

Sort: keep only the questions with something new since the previous discussion. Early on that means understanding a baseline paper; later, the user's own direction; then the work itself (implementation plan, experiments and results).

Cells:
- first: `# Research Discussion`, then `<Project>: “<baseline paper title>”`, then the date;
- then one cell per question, titled by it (`# Research Question`, `# Implementation Plan`, `# Experiments & Results`, ...);
- last: `# Feedback`, left empty, because the user fills it in during the meeting.
