---
name: terminology
description: Keep the project's terms precise and consistent in GLOSSARY.md. Use when a term is vague, overloaded, or used in two ways, when the user defines or renames a concept, or when you write or edit a glossary.
---

# Terminology

One meaning per term, and one term per meaning, for the user, every agent, and every document of the project.

The glossary is `GLOSSARY.md` in your own folder (the one the project's `AGENTS.md` assigns you). Also read the `GLOSSARY.md` in the other models' folders (read-only), and reuse a wording the user already agreed there.

## During any task

- **Conflicts.** When the user uses a term in a way that conflicts with a glossary, say so at once: "The glossary defines X as A, but you seem to mean B. Which is it?"
- **Fuzzy terms.** When the user uses a vague or overloaded term, propose a precise one: "By 'model', do you mean the threat model or the learning model?"
- **Edge cases.** When the relation between two concepts is discussed, test it with a concrete scenario that probes the boundary between them.
- **Sources.** When the user states how something works, check whether the code, the papers, and the notes agree, and surface any contradiction.
- **Record at once.** When a term is resolved, update `GLOSSARY.md` right away, one term at a time. Create the file when the first term is resolved. Format: [GLOSSARY-FORMAT.md](GLOSSARY-FORMAT.md).
