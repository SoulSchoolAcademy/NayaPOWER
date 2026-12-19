# The Smart Vault, Corrected — V2 in Plain Words

*For Shawn. The technical version is `smart-vault-v2.ai.md`; the buildable draft is `vault-grants-v2.migration.sql`; the proof plan is `first-independent-test.md`. Design only — nothing here is applied or live.*

## IN A NUTSHELL

Your law for the Node has two parts: mail and conversations are **never** read — sealed shut, no permission exists. Everything else a citizen puts in is read **only** when they say yes — to specific items, for one specific job, for a short time — and every read leaves a receipt they can see.

The first design (V1) didn't match that law. Its lock was a **standing key**: once a Naya held a citizen's key, she could read *anything* in that citizen's vault, for as long as the key lived. No list of items. No expiry. No record of what she read. V2 throws that lock out and builds the one your law describes: **the key only proves who is asking — permission is a separate thing, granted per ask, and it runs out.**

And the honest headline stays the honest headline: the Vault still doesn't exist in production. V2 is the corrected blueprint. It gets built and proven in a test room first, and it only touches real citizens' world on your tap.

## WHAT CHANGES FROM V1, AND WHY

**1. The key stops being a master key.**
In V1, the key *was* the permission. In V2, the key is just ID — it proves which Naya is knocking. A key by itself opens nothing, ever. What opens a note is a **grant**, and only a grant.

**2. Permission becomes a grant — small, specific, and short-lived.**
When Naya wants to work with something of yours, she has to ask, and the ask names: **these exact items** (say, three notes), **for this exact job** ("plan my next episode"), and you choose **allow once** or **allow for this task**. Every grant has a clock on it — at most an hour for a one-time read, at most a day for a task — and when the clock runs out, the permission is simply gone. A longer job asks again. Asking is cheap; standing permission is what we're abolishing.

**3. If the note changes, the permission doesn't follow it.**
Your yes attaches to the note *as it was when you approved it*. If the note is edited afterwards, the old permission stops working — Naya has to ask again for the new version. Nobody reads a version of your words you never approved.

**4. Every read leaves a receipt — and so does every refused knock.**
The moment Naya reads something under a grant, it's written into a ledger that can't be edited or erased. Your receipt shows two lists, kept separate on purpose: **what you allowed** and **what she actually read**. If she was allowed three notes and read two, the receipt says exactly that. And if anyone knocks without permission — wrong job, item not on the list, grant expired — that knock is recorded too, with the reason it was refused. One honesty note: a refused knock is recorded under the name the knocker *claimed* to be. If someone knocks pretending to be Naya, the receipt shows the claim — labelled as a claim, not proof of who it really was. A successful read, by contrast, is proven: it took the real key.

**5. Revoking is one tap and it's instant.**
You can kill any live grant at any moment, and the very next knock is refused. There's no cache, no grace period, no "it takes effect tonight." The lock checks the live permission on every single read.

**6. Mail and conversations are outside the permission system entirely.**
This is the part that matters most: in V2, a saved message **cannot be put on a grant at all** — the database itself refuses the row, not just the app. Even if someone hand-forged a permission, the gate still refuses mail-shaped content. And nothing mail-shaped can flow out of the vault into feeds, projections, or learning jobs. The road out is strict in general, too: the projection road that feeds the rest of the network only carries items you have **made public** through the separate share act — a private note can't ride it either, seal or no seal. There's no "allow" button for mail because the road doesn't exist. That's your "sealed by construction," built into the database instead of written in a policy.

**7. Sharing out stays a separate door.**
Letting Naya *read* a note for a job never publishes it. Publishing is still your act alone, with a preview of exactly what leaves, confirmed by you — the rule V1 already had right, kept as-is.

## WHAT STAYS FROM V1

The good bones: citizens can only ever see their own vault (row-level security), keys are stored only as hashes (the real key is never written down anywhere), nothing can be deleted by app code, and the history ledgers are append-only — nobody can rewrite the past, including us.

## WHAT V2 DOESN'T PRETEND

- **It's a design, not a building.** Nothing is applied. The road is: this design gets cross-checked by the second team → it's built in an isolated test room → the independent test (three notes granted, a fourth not, one message — exactly three reads, zero others, receipt matching) has to pass → **then** it comes to you for the tap to apply → then it's proven live.
- **Two honest limits.** First, V1 puts citizen-saved messages inside the same vault as notes; V2 seals them completely wherever they sit, but whether they *belong* in this vault or in the sealed store beside mail is a product call that's yours. Second, the deepest version of "no road in" for mail — encryption the system itself can't undo for an AI — is named in the spec as the target. What V2 builds now is every road closed and guarded at the database layer, which is strong and provable; the spec says plainly which step remains beyond it.
- **Team vaults wait for your word.** Grants only cover a citizen's *personal* vault. For a shared team vault, somebody has to be able to say yes for the group — one member? everyone? a steward? — and that's your call, not ours. Until you rule, the machinery simply says no to every read of team content by an outsider, and writes the refusal down. Nothing sneaks through in the meantime.
- **The version lock reads a fingerprint.** Point 3 above works off each note's recorded fingerprint: any builder path that changes a note must rewrite its fingerprint in the same breath. The spec names this as a guarded assumption — written down and ruled on, not silently trusted.

## WHY IT MATTERS

This is the difference between "trust us, we don't read your stuff" and "here is the lock, here is the receipt, check it yourself." The first is a promise. The second is a machine. Your whole positioning for the Node — *your knowledge, your intelligence, your permission, your world* — is only true if the machine underneath actually works this way. V1's standing key would have made the promise a lie the day it shipped. V2 is the design where the promise and the machinery say the same thing.
