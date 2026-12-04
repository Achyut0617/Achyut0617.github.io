# achyut0617.github.io

Portfolio of **Achyut Yesare**, live at **https://achyut0617.github.io/**. It focuses on edge AI and ML systems, and the project cards keep themselves up to date from GitHub.

## How it stays current
| Layer | When | What it does |
|---|---|---|
| `.github/workflows/refresh-data.yml` | every 3 h, on config/script changes, or **Actions → Refresh projects → Run workflow** | Runs `scripts/build_data.py`: lists every repo, reads README, file tree, languages, commits and releases, writes `data/projects.json` and `data/docs/<repo>.md`, then commits. |
| Browser (`assets/app.js`) | every visit | Loads the newest `data/projects.json` from `main`, then asks the GitHub API for fresh push times and stars, and shows any brand-new repo at once. |

## Representation parameters: `config/site-config.json`
| Key | Meaning |
|---|---|
| `repos.include_forks` / `repos.exclude` | Which forks appear; which repos never appear. |
| `repos.show_new_repos_automatically` | New repos show up without editing anything. |
| `featured`, `order` | Which cards lead, and the default order. |
| `categories`, `category_overrides` | Filter chips, and which chip each repo sits under. |
| `titles` | Display names for repos. |
| `card.fields`, `card.max_*` | Which blocks a card shows (tagline, pipeline, specs, metrics, languages, stack, activity, doc) and how many items of each. |
| `facts` | Verified facts passed to the LLM as ground truth. |
| `pinned` | Verified card fields (tagline, pipeline, specs, metrics, stack, hardware, status) that override the LLM on the card. |
| `llm` | Gemini model preference list, temperature, input limits and the pause between calls. |

## AETHER documents
Every card links to `project.html?p=<repo>`: a 15-stage document (introduction → motivation → first principles → mechanism → architecture → maths → diagram → implementation → experiments → applications → comparisons → trade-offs → research → quick reference → checkpoint questions).

- **With `GEMINI_API_KEY`** set as a repository secret, Gemini writes each document from the repo's README, file tree and dependency files, using `scripts/prompts/project_spec.md`. The prompt forbids invented numbers. A document is regenerated only when its repo changes (`data/cache/`), which keeps usage inside the free tier.
- **Without the key**, the README is mapped onto the same 15 stages.

The script picks the first model from `llm.preferred_models` that your key can use, else the newest Flash model.

## Run locally
```bash
GITHUB_TOKEN=... GEMINI_API_KEY=... python scripts/build_data.py   # or --source local:<dir of clones>
python -m http.server 8000
```
Plain HTML, CSS and JavaScript, with no build step. `assets/lab.js` is the interactive quantization demo in the hero.
