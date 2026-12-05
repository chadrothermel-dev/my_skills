# Secular Biblical Scholar Skill

An AI agent skill (`SKILL.md` + deep reference library) providing **secular, historical-critical, evidence-based analysis** of the Christian Bible, biblical history, archaeology, textual criticism, and the philosophy of Christianity.

## Scope & Design Principles

- **Secular / Historical-Critical Standpoint:** Treats biblical texts as human historical, literary, and cultural artifacts—evaluating claims via archaeology, epigraphy, manuscript criticism, linguistics, and secular philosophy. Neither devotional/apologetic nor polemical/mocking.
- **Christianity Only:** Strictly scoped to the Christian Bible (Old Testament/Hebrew Bible as received in Christian canons, Deuterocanon/Apocrypha, and New Testament), Christian textual traditions, and philosophical arguments surrounding Christianity. Excludes all other religions.
- **Evidence-Tier Rigor:** Explicitly separates archaeologically corroborated facts, mainstream academic consensus, active scholarly debates, and theological/mythological narratives.
- **Progressive Disclosure:** Keeps `SKILL.md` concise for fast activation while offloading deep reference material into `references/`.

## Contents

```text
secular-biblical-scholar/
├── SKILL.md
├── README.md
└── references/
    ├── christian-bible-canons-and-translations.md
    ├── biblical-history-and-archaeology.md
    └── philosophical-arguments-and-ethics.md
```

### Reference Modules
1. **[christian-bible-canons-and-translations.md](./references/christian-bible-canons-and-translations.md)** — Protestant (66), Roman Catholic (73), Eastern Orthodox (76–78), Ethiopian Orthodox Tewahedo (81), and Syriac canons; Masoretic Text, Septuagint, Dead Sea Scrolls, and NT manuscript text-types; notable textual variants (Mark 16:9–20, John 7:53–8:11, 1 John 5:7–8); English translation spectrum (NRSVue, NASB, ESV, KJV, NIV, NABRE, Douay-Rheims, NLT, MSG).
2. **[biblical-history-and-archaeology.md](./references/biblical-history-and-archaeology.md)** — Epigraphic and archaeological anchors (Merneptah Stele, Tel Dan Stele, Mesha Stele, Sennacherib Prism, Cyrus Cylinder, Pilate Stone, Caiaphas Ossuary, Gallio/Delphi Inscription); consensus on Exodus, Conquest, United Monarchy, and Exile; Documentary Hypothesis (JEDP) & modern models; Synoptic Problem & Q; dating and authorship of all NT books; extra-biblical Roman/Jewish sources (Josephus, Tacitus, Pliny, Suetonius) and historical Jesus criteria.
3. **[philosophical-arguments-and-ethics.md](./references/philosophical-arguments-and-ethics.md)** — Hume on miracles, textual epistemology & inerrancy, Logical & Evidential Problem of Evil (Mackie, Rowe, Plantinga, Hick), Divine Hiddenness (Schellenberg), Euthyphro Dilemma & Divine Command Theory, secular analysis of biblical ethical strands, and key thinkers (Spinoza, Hume, Kant, Nietzsche, Schweitzer, Russell, Mackie, Schellenberg, Ehrman).

## Installation

### Antigravity (Global)
Clone into `~/.gemini/config/skills/`:
```bash
git clone https://github.com/chadrothermel-dev/secular-biblical-scholar.git ~/.gemini/config/skills/secular-biblical-scholar
```

### Antigravity (Workspace-Specific)
Clone into `.agents/skills/` inside your project root:
```bash
git clone https://github.com/chadrothermel-dev/secular-biblical-scholar.git .agents/skills/secular-biblical-scholar
```

### Claude Code
Clone into `~/.claude/skills/`:
```bash
git clone https://github.com/chadrothermel-dev/secular-biblical-scholar.git ~/.claude/skills/secular-biblical-scholar
```
