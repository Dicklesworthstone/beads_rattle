# Rebase of 37-leftovers onto the newest join

Your tree is now the joined port (join-26: round 1 and the round-2 slices joined so far) with your
slice joined in. At the 1 points below your change was NOT applied, because another slice changed the same lines:
the tree has the other slice's version there. `-` lines are what the frozen base had, `+` lines what YOUR change made of them.
Read the tree's version at each point and bring your change's intent in on top of it, keeping what the other slice added.
Your old tree is beside it, as `trees/37-leftovers.round2b`, to read.

## shell/src/lib.rt: 37-leftovers changed frozen lines 876-879, which the current base has changed too:

```
   -     // Without this one `br` keeps the change in its database, and leaves the file as it was.
   -     if !it.no_db && !it.no_flush && !write::open_sync_lock() {
   -         return Err(fail(LOCKED, 7));
   -     }
```

