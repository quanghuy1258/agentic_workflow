---
name: research-workspace
description: Organize literature-based research in the agent's own folder (`Claude/`, `ChatGPT/` or `Gemini/`, as set by the project's AGENTS.md). It covers index.md as a catalogue of every paper with its read depth, notes as Markdown-cell Jupyter notebooks built from plain-text sources, sources/ for downloaded papers plus TO_DOWNLOAD.md for downloads that failed, experiments/ with numbered scripts and JSON results, and work/ for text dumps. Use it whenever the user adds papers, PDFs or slides, asks to read, summarize, compare or survey papers, wants research notes, a state of the art, research gaps or brainstorming on a research direction, asks for a small numerical experiment to check a claim, or needs a progress brief for a supervisor or lab meeting, even if they never mention folders or notebooks.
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

Tag every factual claim in notes and briefs, because the user will repeat these claims to a supervisor and needs to know which ones are solid:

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

Write notes in the user's language. Start with a short header: the question, the method (local first or searched), and the meaning of the tags. Name notes by topic (`D3_state_of_the_art`, `GAPS_research_gaps`). For a meeting, use `BRIEF_<YYYY-MM-DD>_<topic>`.

## Experiments

- `<folder>/experiments/eN_<short_name>.py` writes `<folder>/experiments/eN_<short_name>_results.json`, with parameters, seeds and results, so that numbers can be quoted without rerunning.
- Keep them small: seconds to minutes on a laptop. Number them in order, and use `eNb` for a follow-up run of the same idea.
- Quote results in notes as **[computed, EN]** with the sizes tested.

## Research flow

Unless the project's rules say otherwise:

1. **Read local materials first.**
2. **Brainstorm before searching.** Derive ideas from the problem's structure, hidden assumptions, and contradictions between papers or between a paper and its code. Don't let search results shape the first ideas.
3. **Run small checks** where a quick computation can confirm or kill a claim.
4. **Search to position, not to judge.** Report what already exists and what is different. Overlap with existing work does not reject an idea, because a known mechanism with a new insight is still a contribution. Never present someone else's idea as new; always cite.
5. **Conclude**, with tags and stated confidence.

Avoid notes that only "propose, then reject". If an idea fails, say what still remains open. Gaps are more useful to the user than verdicts.

## Progress brief (for a supervisor or lab meeting)

Use one notebook, `<folder>/notes/BRIEF_<date>_<topic>`:
1. one-line conclusion per topic, in a table with the main evidence;
2. what has been established, tagged;
3. principles and decisions agreed with the user;
4. open research gaps, saying whether they have been checked against existing work yet;
5. next steps;
6. decisions to ask the supervisor;
7. limits: no hardware, small sizes, papers only skimmed.

Point to the detailed notes instead of repeating them.
