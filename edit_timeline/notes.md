# Edit Timeline - notes

## The New Thing – a timestamp is not a number

`01:05` is text, so it cannot be added or subtracted until it is split on `:` and both parts are turned into integers. To go from `mm:ss` to seconds I compute `minutes * 60 + seconds`, so `01:05` becomes `1 * 60 + 5 = 65` seconds. To go back I use `//` for whole minutes and `%` for the rest, so `65` seconds becomes `65 // 60 = 1` minute and `65 % 60 = 5` seconds, written `01:05`. One example in each direction: `00:12 -> 12 s` and `167 s -> 02:47`.

## The New Thing – scaling to a strip

The strip is 240 pixels wide and represents the whole span from the first start to the last end:

    scale = 240 / span_seconds
    x0 = round((start_s - first_start) * scale)
    x1 = round((end_s - first_start) * scale)
    block_width = max(1, x1 - x0)

I round to the nearest pixel and then force at least one pixel, so a clip shorter than one block is drawn as one pixel instead of disappearing; a missing clip would make the picture lie, while one slightly wide pixel only makes it coarse. Gaps are simply pixels that no block covers, and where two clips overlap the later block is drawn over the earlier one, with one white pixel at its start so the two blocks can still be told apart.

## Hand check

`hands` is `00:52` to `01:04`:

    00:52 -> 0 * 60 + 52 = 52 s
    01:04 -> 1 * 60 + 4  = 64 s
    length = 64 - 52 = 12 s

The program prints `length 12 s`, so the conversion agrees with the arithmetic by hand.

## Decisions

- A zero-second clip is reported as a warning and still gets a one-pixel block, so it cannot silently disappear; it adds 0 s to the total.
- The total is built with a loop (`total += clip["length"]`), never with `sum()`.
- `timeline.csv` stores `length` in seconds; `start`/`end` keep the original `mm:ss` text and `start_s`/`end_s` keep the converted numbers.
