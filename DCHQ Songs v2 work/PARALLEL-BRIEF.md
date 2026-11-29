# Brief for one helper: correct one batch by hand (27 Nov ~13:40, parallel finish)

The user asked to finish DCHQ Songs v2 fast. All remaining songs are drafted (draft_chunks.py) into batches 29-36,
the medleys into batch 37, and the damaged hymn will be batch 38. Several helpers work side by side, ONE BATCH EACH.
The main session builds, installs and records every batch afterwards, one at a time. Your job ends at a batch that
passes verify_words.py.

Work folder (cd here for every command):
`C:\Users\tochy\OneDrive\Desktop\propresenter 7 theme claude\DCHQ Songs v2 work`

## Read first
1. rules.md (how each song is cleaned) and HOW-TO-CONTINUE.md: the "One batch, step by step" section (step 2 is your
   job, step 3 is your check) and all the "Lessons" sections.
2. patch_batch28.py: the worked example. Copy its shape: P() and song() helpers, MERGED, LEFT / LEFT_OUT, REVIEW, the
   tidy() pass at the end, the duplicate-title assert, safejson.dump for batch-N.json and batch-N-left-out.json.
3. Your batch: `batch-N-sources.txt` (every old copy's slides) and the draft
   (`python show_batch.py batch-N-draft.json 0 99`).

## Do
- Write `patch_batchN.py`: reads `batch-N-draft.json` (assert its length and first/last `from` file, as batch 28 does),
  applies the hand corrections to EVERY song (title, details, part names, order, slides, notes, changes, check), and
  writes `batch-N.json` and `batch-N-left-out.json` (always write the left-out file, even if empty:
  `{"left_out": {}, "review": []}`). It must be safe to re-run.
- `python patch_batchN.py`, then `python verify_words.py batch-N.json` must say 0 errors. Read the warnings (lost
  lines often mean a dropped part) and fix what is real.
- Titles: real title, title case, unique, no ? : * " < > | / \ characters. Confirm a published song's title/writers with
  one WebSearch (standard mode); fill details only when a source confirms them. Public-domain hymns: check the words on
  hymnary.org (WebFetch) if you can; restored words go in "added_words" and in changes. If you cannot reach the web,
  keep the church's words and add a check item. Never guess a word.
- Copies of one song next to each other (or a block marked "(moved here from batch M)") become one song (merge).
- A draft that is a second copy of a song ALREADY BUILT in batches 1-28 (search progress.json "batches" titles and the
  DCHQ Songs v2 library folder listing for its first words; verify_words.py says "title already used"): leave it out
  (LEFT_OUT). If it adds nothing, the reason says so (it becomes "not_copied"). If it is much fuller or adds English
  meanings, leave it out too and write a yes/no question for the user in REVIEW (and in your report, with a short key
  such as "song-name-full"), as patch_batch28.py did for "Olorun to lagbara".
- Not songs (announcements, bank/account details, teaching lists, spoken readings): LEFT_OUT with the reason.
- Do not postpone songs: finish every draft in your batch.

## Never
- Never run draft.py, draft_chunks.py, build_v2.py, finish_batch.py or rebuild_fixed.py.
- Never edit progress.json, inventory.json, REVIEW.md, HOW-TO-CONTINUE.md, LOCK, or any other batch's files.
- Never write to or change anything in ...\ProPresenter\Libraries (old or new library). Read .pro files from disk only
  (proread.py / the sources file).
- Never call ProPresenter (port 1025) or Praise Lyrics (port 8777), and never touch ProPresenter, Resolume or the
  Praise Lyrics app.
- Never paste song lyrics into your final report. Titles are fine; summaries only.

## Report (your final message, at most ~15 lines)
- Batch N: songs in batch-N.json, drafts merged, files left out (file name + one-line reason).
- Questions for the user (key + the question), if any.
- Hymns checked on hymnary.org (and the result in a few words).
- verify_words.py result (errors, warnings) and anything the main session must know (for example a song that
  also appears in another batch 29-37: do not merge across batches, just report it).
