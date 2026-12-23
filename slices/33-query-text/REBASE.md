# Rebase of 33-query-text onto the newest join

Your tree is now the joined port (join-17: round 1 and the round-2 slices joined so far) with your
slice joined in. At the 2 points below your change was NOT applied, because another slice changed the same lines:
the tree has the other slice's version there. `-` lines are what the frozen base had, `+` lines what YOUR change made of them.
Read the tree's version at each point and bring your change's intent in on top of it, keeping what the other slice added.
Your old tree is beside it, as `trees/33-query-text.round2b`, to read.

## shell/src/store/merge.rt: 33-query-text added lines where the current base has changed the lines on both sides:

```
   +         let empty_assignee = issue.assignee.is_empty() && is_text(find(b"assignee", &parts));
```

## shell/src/store/merge.rt: 33-query-text added lines where the current base has changed the lines on both sides:

```
   +             empty_assignee,
```

