# Prove It From the Bytes — One Slim Pass

SN-4913 · LAW / METHOD

**Created:** 2026-12-01T20:30:02Z

## Hook

Two slow ways of proving a part is real failed; one slim way took fifty-eight seconds — and caught a pink hazard hiding in a name, not a colour.

## Nutshell

When the family audit had to prove which parts of seventeen pages were real and which were rebuilt, two slow ways failed and one slim way worked: count a few fixed anchor strings, then run one whitespace-collapsed verbatim-probe pass — fifty-eight seconds across all seventeen builds — and every part's provenance was proven. The same audit caught a hidden pink hazard: a colour variable NAMED --magenta whose value is the deep, lawful #a21caf. The name was the danger, not the colour.

## Human

We needed to know, for every page, whether its pieces were the family's real parts or look-alikes built from scratch. Reading whole pages over and over was too slow and proved nothing. So we counted a few words that only the real parts carry, and made one quick, careful pass comparing the real code itself. That settled every page. And it taught us to check a colour's value before crying pink — one variable is called magenta but holds a deep, proper purple.

## Child

If you want to know whether a page is built from the real pieces, do not read the whole page a hundred times. Count a few special words once, then do one quick careful check — like checking a puzzle by its corner pieces instead of shaking the whole box out forty times. And if a colour's name sounds scary, look at the colour itself before you worry.

## Grandma

Slow and heavy is not thorough, dear — it is just slow. One slim, careful look proved more than an afternoon of heavy searching, and it even found a trap hiding in a name: a colour called magenta that is really a deep, proper purple. Names can mislead; the thing itself is what counts.

## What it's not

Not a full-file scan, not a regex over hundreds of megabytes, and not forty-one separate greps. Both heavy ways were tried and dropped: one Python regex mega-pass over ~200 MB of page bytes ran 314 seconds and produced nothing; forty-one sequential grep passes took five minutes of wall time for counts a single pass gives.

## What it means

1. Provenance is provable cheaply: fixed-string anchor counts plus one slim whitespace-collapsed verbatim-probe pass settle "real part or rebuild" for any element on any build.
2. A variable's name is not evidence — only its value is. --magenta = #a21caf is lawful deep magenta; flagging by name alone would cry pink where there is none.
3. Failed approaches are dropped, not repeated: the 314-second mega-pass and the 41-pass grep are retired methods, named here so no lane wastes an afternoon rediscovering them.

## Why it matters

1. Every lane now has a fast, honest way to prove harvest-versus-invention — the exact question the one-family audit exists to answer.
2. Name-based colour flags would send makers hunting a pink that does not exist; value-based checks keep the no-pink law enforceable without false alarms.

## How it connects

Born in the one-family sync audit behind SCORECARD-TO-TEN.md (2026-12-01): this is the probe method the scorecard's provenance counts rest on, and it rides with the Hub Complete Set's byte-proof checks and every lane's harvest proof from now on.

## How to apply

1. Pick two or three fixed anchor strings unique to the real part.
2. Count them in one pass over the build.
3. Run one whitespace-collapsed verbatim probe of the part's core block against its source.
4. For colour hazards, grep the variable's definition and read its VALUE before naming a violation.

## What's in it for you

Proof in under a minute instead of an afternoon — and a pink alarm you can trust, because it only rings for real pink.
