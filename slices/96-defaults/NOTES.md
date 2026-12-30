# Slice 96-defaults: notes

## What was wrong

A list of 2,846 lines with settings of every kind, played by both programs side by side, led here. The port differed from `br` in these:

- `display.color: true` did nothing off a terminal: `list`, `ready`, `search`, `query run` and `epic status` stayed plain there (S116.1). `show` alone had the colours.
- `create --file` passed over `default_priority`, `default_type` and the three settings on the length of ids (S116.2, S116.3).
- Lengths of 0 or with a `+`, and chances like `nan`, `inf` or `1e-7`, were read in another way. An empty `default_type` and one with a space ended the command.
- A fault of the settings' type or of the id was told alone, though the title was wrong too, and `q` told its warnings on labels too early (S116.4).
- `dep list` drew its panel on a terminal with `display.color: false`. The list hadn't shown that, since it knows no terminal; the case `defaulted_color_deps_no` did.

The core checked the length of an id with a rule of its own for the usual lengths. It takes the length from its caller now (`sizes` in `specs/Create.antt`), and the shell
works it out from the settings (`shell/src/newids.rt`).

## What is tested, and what isn't proved

- The 366 cases, with 85 error texts and the warnings, against `br` 0.7.6.
- Proved: for the length that it is given, `create --file` makes the ids that `specs/Create.antt` says, and tries the next one if one is taken.
- Not proved: how the settings are read, which length comes of them for `create --file`, the colours off a terminal and the order of the faults. All of that lies in the shell.

## What the cases can't show

- After ten taken numbers of 12 digits `br` tries on, up to 2,001. The port stops at ten there. No case can fill 36^12 ids.
- A chance below 10^-12 is taken as 10^-12.
- A least length beyond what fits into memory makes `br` panic. The port refuses the id.
- One setting under two names, say `default-type` in the file and `BD_DEFAULT_TYPE`, or `config set default-type=` beside a file that has `default_type`: `br` takes one of them at random,
  from run to run (DISC-304). Fourteen runs of each gave both values for eight such settings.
