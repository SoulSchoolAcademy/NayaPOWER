# The Gated Match Serving Contract — in plain words

**What this is.** Smart Match figures out which citizens, spaces, and projects belong together, and says why. This contract names the one safe doorway between that math and anything a citizen ever sees: the module `gated_match.py`, in this folder.

**The one rule.** No match reaches a citizen except through that doorway. Not through the database function, not through a shortcut, not through a hand-run report. One door, always.

**Why the door exists.** The matching math also lives in a database function (the "SQL twin"). That twin is switched on in production today — but it has no privacy gate and it gives no reasons. A match shown without reasons is a bug, and a match shown without the privacy check is a breach of the promise we make citizens: *private by design*. So the twin must never be wired to a page or a feed until it grows a gate and reasons of its own, or is officially retired to a math-checking role. Until then, it is not a serving path.

**What the door does, in order.**
1. **Privacy first.** Before any math runs, the door checks whether the candidate may be found by this viewer at all. If not, the answer is a refusal — and a refused pair gets no score, ever. The math does not even run.
2. **Private content stays private.** What a citizen marked private never moves a score another citizen sees, and never shows up in the "why" text. A private citizen's card is computed only from what they chose to make public.
3. **Then the math.** The door runs the same engine, unchanged. The gate decides *who* may surface — it never bends a score.
4. **Every match explains itself.** A match that surfaces always carries its reasons in plain words. A match with no reasons is withheld, not shown.
5. **A match is an offer to connect — nothing more.** It never means "you may message them" and never grants access to anything. We say **Connect**, never "follow."

**The honesty stamp.** The engine's tuning was proven only against made-up citizens. No real citizen has ever told us "these five feel right." So every result the door serves is stamped **provisional** — good math, honestly labeled, waiting for real people to tune it. Nobody may present the tuning as proven until that day.

**What is NOT done.** Building the door is not switching it on. No page serves these matches yet, and no citizen has seen one. Switching it on — choosing which surface serves matches, and turning the key — is **Shawn's decision** (the serving-chain ruling). Until he rules, citizen-visible matching is zero, and that is the truth to report.

— Resolve's lane, 2026-11-30. Machine form: `GATED-MATCH-SERVING-CONTRACT.ai.md`. Code: `gated_match.py`. Proof: `test_gated_match.py`.
