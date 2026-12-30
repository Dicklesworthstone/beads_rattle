# Slice 93-first-refusal: notes

## What was wrong

- `query save` with the import declined wrote its query beside a policy that `br` refuses.
- `query save`, `query delete` and `gate report` stored a changed file that `br` doesn't take, one with a broken line or beside an unusable prefix, and
  then did their work.
- `capacity exempt`, `renew` and `revoke` granted or refused by their own words where `br` first refuses the policy, the prefix or the file; with
  `--no-db` they granted beside an unusable prefix.
- Reads answered beside an unusable prefix although an import was due.
- Many other commands ended with the right status but named another fault than `br`.

So with two faults in one tracker the port could write where `br` writes nothing. Each fault had its cases long since, but no case had two.

## What is tested, and what isn't proved

- The 245 cases here, their error texts and warnings, against `br` 0.7.6.
- Lines outside this repository that compare the two programs: 800 with an import that is due, 1,540 with one that is declined, 1,382 of the capacity
  writes. All are the same.
- Nothing of it is proved. The order lies in the shell (`lib.rt` `opened` and `asked`, `dbwrite.rt`, `setup.rt`).

## What the cases can't show

- What `br` does where it can't use `TMPDIR`: with `--no-db` that ends a command with 2 before the file's path is looked at, and the port says 7
  for the path. That is open.
- A fault in the user's own configuration beside one in the tracker's.
