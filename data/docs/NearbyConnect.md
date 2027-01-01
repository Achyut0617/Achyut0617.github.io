# NearbyConnect
*Location-aware networking app + area-intelligence and author-profiling data pipeline (FastAPI, React…*
> This document was assembled automatically from the repository README. It is rewritten in full AETHER depth on the next sync with the LLM.

## 01 · Introduction
_Not covered in the README yet._

## 02 · Motivation
_Not covered in the README yet._

## 03 · First principles
_Not covered in the README yet._

## 04 · Mechanism
### Data pipeline (Phase 4)
- **Stage A — Place intelligence:** given a place (e.g. "Loni Kalbhor, Pune"),
  pull trusted facts (Wikipedia/Wikidata/OSM) and derive area keywords/hashtags.
- **Stage B — Area trends (aggregate only):** search those terms on Reddit and
  YouTube and report **topics and counts**, never individuals. A topic appears
  only if ≥ 20 distinct accounts used it.
- **Stage C — Author profiling (consent/benchmark only):** a scikit-learn model
  that estimates occupation (student / teacher / researcher / industry / other)
  with probabilities and plain-English reasons. Trained and measured on
  **synthetic labelled data**; usable on a user's **own** account with consent.
### NearbyConnect
Location-aware networking + an area-intelligence and author-profiling data
pipeline. Built step by step; every step is tested.

- **Backend:** Python 3.12, FastAPI, SQLAlchemy (SQLite dev / PostgreSQL prod)
- **Mobile/web app:** React Native (Expo SDK 58, Expo Router, TypeScript)
- **Data/ML:** OpenStreetMap, Wikipedia/Wikidata, Reddit & YouTube (official
  APIs), scikit-learn for the occupation-profiling model
### Core app (Phases 13)
- `/nearby`: ranks real nearby places against your interests (OpenStreetMap).
- Opt-in people matching **among registered users only** — share location, see
  others with shared interests (rough distance only), send/accept connect
  requests, get push notifications.
- The People tab can require two shared interests. The sender can withdraw
  a pending request. Only the recipient can accept or decline.
- Nearby searches reuse recent results and share a lookup when several
  requests arrive for the same place and radius.
### Accounts
Save a one-use recovery code in Profile before signing out. It expires after
30 days. [Authentication and recovery](docs/AUTHENTICATION.md) explains
the client, API, permissions and the separate push notification token.
See [deployment checks](docs/DEPLOYMENT.md) for running the API on a host.
### Backend (local, SQLite)
```bash
cd src/backend
python -m venv venv                   # optional: keep packages separate
pip install -r requirements.txt
uvicorn main:app --reload             # http://localhost:8000  (docs at /docs)
pytest -q                             # run the test suite
```
### Backend (Docker  PostgreSQL)
```bash
docker compose up --build             # API on http://localhost:8000
```
### App
```bash
cd src/mobile
npm install
npx expo start                        # press w for web, or scan the QR in Expo Go
```
### Train / evaluate the profiling model
```bash
cd src/backend
python -m scripts.train_profiling --n 5000
### and saves the trained model for /me/analyze to use
```
### API keys
Stage B (Reddit/YouTube) is optional and free. Setup steps: `docs/API_KEYS.md`.
Without keys, those sources are simply skipped.

## 05 · Architecture
### Project layout
```
src/backend/
  main.py                 FastAPI app
  routers/                HTTP endpoints (nearby, profile, people, connect,
                          sharing, push, area, profiling)
  services/               logic: osm_client, clean, scoring, matching, push
    place_intel, keywords, trends, sources/   (Stage A+B)
    profiling/            (Stage C: synthetic, features, estimate, model)
  scripts/train_profiling.py
  tests/                  219 offline tests
src/mobile/               Expo app (src/app = screens, src/lib = logic)
.github/workflows/ci.yml  backend tests + mobile typecheck + docker build
```

See `PLAN.md` for the step-by-step build log and `DECISIONS.md` for why things
are the way they are.

## 06 · Mathematics & key formulas
_Not covered in the README yet._

## 07 · Diagram
```mermaid
flowchart LR
  n0["docs"]
  n1["src"]
```
Top-level folders of the repository.

## 08 · Implementation
_Not covered in the README yet._

## 09 · Experiments & results
_Not covered in the README yet._

## 10 · Applications
_Not covered in the README yet._

## 11 · Comparisons
_Not covered in the README yet._

## 12 · Trade-offs & limitations
### Privacy boundaries (enforced in code, see DECISIONS.md)
- No scraping or profiling of specific non-consenting people.
- Area analytics are aggregate-only (k-author threshold).
- No raw location history; coordinates never logged; login and recovery credentials stored as hashes.

## 13 · Research & next steps
_Not covered in the README yet._

## 14 · Quick reference
| Item | Value |
|---|---|
| Stack | Python, TypeScript |
| Files | 120 |
| Commits | 70 |

Run:
```bash
cd src/backend
python -m venv venv                   # optional: keep packages separate
pip install -r requirements.txt
uvicorn main:app --reload             # http://localhost:8000  (docs at /docs)
pytest -q                             # run the test suite
```

## 15 · Checkpoint questions
_Generated with the full AETHER pass._
