# botleague-assignment
*A pixel-oriented recreation of the BotLeague landing page (India's robotics competition platform), built…*
> This document was assembled automatically from the repository README. It will be rewritten in full AETHER depth once the Gemini key is configured.

## 01 · Introduction
_Not covered in the README yet._

## 02 · Motivation
### Tech Stack (and why)
| Tool | Why it was chosen |
|---|---|
| **React** | Lets the UI be broken into small, reusable, testable pieces ("components") instead of one giant HTML file. Each section of the page (Hero, Categories, Footer, etc.) is its own component. |
| **TypeScript** | Adds type-checking on top of JavaScript. Every piece of data (an event, a category, a form's fields) has a defined "shape" in `src/types/index.ts`. If a component tries to use a field that doesn't exist, or passes the wrong type, TypeScript flags it *before* the code ever runs — this catches a huge class of bugs early, which is especially valuable for a beginner still learning the codebase. |
| **Tailwind CSS** | Utility-first CSS framework. Instead of writing separate `.css` files and inventing class names for every element, you compose small utility classes directly in the JSX (`flex`, `gap-4`, `text-white`, `sm:grid-cols-2`...). This made it fast to build a **fully responsive** layout (mobile → tablet → desktop) without writing custom media queries by hand. |
| **Vite** | The build tool that bundles everything and gives instant hot-reload during development. It's the standard, fast way to start a React + TypeScript project today. |
| **lucide-react** | A lightweight icon library, used for all the small icons (wrench, trophy, briefcase, etc.) so we didn't need to design/import custom SVG icon files. |
### Why data is separated from components (data/content.ts)
Rather than typing text directly inside every component's JSX, all the
lists (nav links, events, categories, sponsors, leaderboard rows...) live
as typed arrays in one file. Components then just `.map()` over that
data to render repeating cards/rows. This means:
- Changing content never requires touching layout code.
- If this were connected to a real backend later, you'd only need to
  replace `data/content.ts` with an API call — every component would
  keep working unchanged.
### Why forms don't submit anywhere
The assignment specifies **frontend only, no backend**. The three
sign-up forms in `JoinEcosystem.tsx` are fully functional *as React
forms* — they track what you type using `useState`, validate required
fields, and prevent the page from reloading on submit — but instead of
sending data to a server, they show an on-page confirmation message.
This demonstrates real form-handling skills (controlled inputs, state
updates, `preventDefault`) without pretending there's a backend that
doesn't exist.

## 03 · First principles
_Not covered in the README yet._

## 04 · Mechanism
### BotLeague  Frontend Assignment
A pixel-oriented recreation of the BotLeague landing page (India's robotics
competition platform), built as a **frontend-only** React application —
no backend, no database, no API calls. All "submissions" (the sign-up
forms) are simulated entirely in the browser using React state.
### Placeholder images
The photo assets from the original design aren't available in this
environment, so photos use [Lorem Picsum](https://picsum.photos)
placeholder images, each with a fixed "seed" so the same photo always
shows up in the same spot on every reload (instead of changing
randomly). Sponsor "logos" are shown as a neutral icon + name instead of
real trademarked logos, since we don't have permission to use real
company brand assets.

## 05 · Architecture
### Project Structure
```
src/
  components/       One file per visible section of the page
    Header.tsx                  top navigation bar (with mobile hamburger menu)
    Hero.tsx                    big banner with headline + CTA buttons
    CompetitionsEvents.tsx      live bracket / upcoming / past results
    UserJourney.tsx             4-step "path to the league" timeline
    WhatIsBotLeague.tsx         4-pillar explainer section
    Categories.tsx              Mini Makers / Junior Innovators / etc. cards
    CompetitionDisciplines.tsx  photo grid of sports (Robo Race, etc.)
    WhyRegister.tsx             benefits list + leaderboard preview widget
    JoinEcosystem.tsx           the 3 sign-up forms (Judge/Volunteer/Community)
    Sponsors.tsx                sponsor logo strip
    Footer.tsx                  footer links + social icons
  data/
    content.ts        All the page's TEXT and LIST DATA lives here, kept
                       separate from the components. Want to rename a
                       category, add a sponsor, or change an event date?
                       Edit this one file — no JSX hunting required.
  types/
    index.ts           TypeScript interfaces describing the shape of
                       every piece of data used above.
  App.tsx              Assembles all the components in page order.
  main.tsx             React's entry point (renders <App /> into the page).
  index.css            Tailwind import + design tokens (brand colors,
                       fonts) defined once and reused everywhere.
```
### Design Decisions
- **Dark theme with a red accent** — matches the "robotics arena / sports
  league" energy of the reference screenshots (dark background, bold red
  CTAs, gold accents for leaderboard/trophy elements).
- **"Anton" display font for headings, "Inter" for body text** — a bold
  condensed font for big headlines gives the sports-competition feel,
  while Inter keeps paragraph text and forms easy to read.
- **Mobile-first responsive layout** — every section uses Tailwind's
  responsive prefixes (`sm:`, `lg:`) so the same markup reflows from a
  single column on phones up to multi-column grids on desktop.

## 06 · Mathematics & key formulas
_Not covered in the README yet._

## 07 · Diagram
```mermaid
flowchart LR
  n0["public"]
  n1["src"]
```
Top-level folders of the repository.

## 08 · Implementation
### How to Run It Locally
1. Install [Node.js](https://nodejs.org/) (v18 or newer) if you don't have it.
2. Open a terminal in this project folder and install dependencies:
   ```bash
   npm install
   ```
3. Start the local dev server:
   ```bash
   npm run dev
   ```
4. Open the URL it prints (usually `http://localhost:5173`) in your browser.

To build the optimized production version:
```bash
npm run build
```
This outputs static files into a `dist/` folder that could be deployed
to any static host (Vercel, Netlify, GitHub Pages, etc.).

## 09 · Experiments & results
_Not covered in the README yet._

## 10 · Applications
_Not covered in the README yet._

## 11 · Comparisons
_Not covered in the README yet._

## 12 · Trade-offs & limitations
_Not covered in the README yet._

## 13 · Research & next steps
_Not covered in the README yet._

## 14 · Quick reference
| Item | Value |
|---|---|
| Stack | TypeScript, CSS, HTML, lucide-react, react, react-dom, react-router-dom |
| Files | 28 |
| Commits | 1 |

Run:
```bash
src/
  components/       One file per visible section of the page
    Header.tsx                  top navigation bar (with mobile hamburger menu)
    Hero.tsx                    big banner with headline + CTA buttons
    CompetitionsEvents.tsx      live bracket / upcoming / past results
    UserJourney.tsx             4-step "path to the league" timeline
    WhatIsBotLeague.tsx         4-pillar explainer section
    Categories.tsx              Mini Makers / Junior Innovators / etc. cards
    CompetitionDisciplines.tsx  photo grid of sports (Robo Race, etc.)
    WhyRegister.tsx             bene
```

## 15 · Checkpoint questions
_Generated with the full AETHER pass._
