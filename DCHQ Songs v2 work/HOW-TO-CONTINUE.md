# How to continue DCHQ Songs v2 (for a fresh session)

The goal is to make the ProPresenter library "DCHQ Songs v2" from "DCHQ Songs" (1,254 files, about 909 different songs), in batches of about 50. Read rules.md first. Batch 1 (5 songs) and batch 2 are finished examples: look at batch-1.json and batch-2.json to see the style.

## Safety (always)
- Never write to `...\Libraries\DCHQ Songs`. Read it from disk only (the scripts do).
- Never use ProPresenter's API to read songs (port 1025): looping over songs crashed it. One `/v1/libraries` call per batch to check the new files appear is fine.
- Never restart, close or click in ProPresenter, Resolume or Praise Lyrics.
- Stop if a service looks live: `http://127.0.0.1:8777/events` shows slide text that changed in the last 10 minutes.
- Never paste lyrics into chat messages or reports.
- `LOCK` in this folder means another session is working, if it was modified in the last 45 minutes. Touch it at the start of every batch, and delete it when you stop.

## One batch, step by step
Use N for the next batch number: the highest in progress.json `batches`, plus 1. If batch-N.json exists but progress.json doesn't list N, that batch was started and not finished: continue it from step 2, without drafting again.

1. `python draft.py N` writes batch-N.json (the automatic draft of the next 50 songs not yet done) and batch-N-sources.txt (every old copy's slides, to read).
2. Read batch-N-sources.txt, and the draft with `python show_batch.py batch-N.json 0 13` (then 13 26, and so on). Correct the draft by hand. The easy way is a `patch_batchN.py` like patch_batch2.py: the hand corrections, applied on top of the draft, which can be re-run safely. Merged songs leave the batch; their files join the song they merged into. For each song:
   - **Copies:** songs next to each other A to Z that are really the same song (spelling variants such as n'otutu / n'ututu, or a shorter typing of it) become ONE song: merge their `from` lists and keep the fullest, best-typed text. Two different songs drafted as one become two.
   - **Title:** the song's real title, title case, complete. For a published song whose real title differs from the first line the church used (Holy Forever = "A thousand generations..."), use "Real Title (First Words)" so the operator finds it either way. Confirm a published song's title and writers with one WebSearch (standard mode). If nothing confirms it, use the first line. Keep an English meaning in brackets when the church's own first line has one. Every title must be unique in the library.
   - **Details:** `{"author", "artist", "publisher", "year", "number"}`, only what a source confirms. Usually none for local songs.
   - **Parts:** name them by the lyrics: Verse 1, Verse 2, Pre-Chorus, Chorus, Bridge, Vamp, Tag, Intro, Instrumental, Outro. The chorus is the hook that comes back. A short one-part praise song is "Chorus". Never two parts with one name.
   - **Song order:** only from the repeats in the church's copy (draft.py builds it from the copy's repeated slides). Never invent an order. If the copy shows no repeats, `"order": null`.
   - **Slides:** mostly 2 lines, one sung phrase per line, a phrase never split between slides. A native line plus its (English meaning) line stay on the same slide.
   - **Cut-off lines:** many old slides lost the text after a curly apostrophe ("life's" became "life"). If another copy has the full line, use it. If it is a public-domain hymn, restore it from hymnary.org (WebFetch with yes/no questions about the exact words), put the restored words in `"added_words"`, and say so in `changes`. Otherwise leave it and add a `check` item.
   - **Doubts:** copies that disagree on a word, spellings you cannot confirm, a part name you are unsure of: pick the copy that looks most careful and add a short `check` item. Never change a word silently, and never guess a word.
   - **Notes:** repeat counts ("Sung 3 times"), singer labels (Leader/Response) and English meanings that were in old part names go in the part's `notes` list (one string per slide, items separated by "; "). Operators see notes; the screens don't.
   - **changes:** a short, plain list of what was done. **check:** what the worship leader should confirm.
   - Not songs (announcements, account details), empty files and medleys are skipped by draft.py. Leave them.
3. `python verify_words.py batch-N.json` must show 0 errors. Read the warnings: lines of the old copies missing from the new song are often a sign of a part you dropped.
4. `python build_v2.py batch-N.json --install` builds out/batch-N/*.pro and copies them into the DCHQ Songs v2 library. It never overwrites. Then `python check_shape.py out/batch-N` must say 0 slides with a different shape.
5. Add every file in the batch's `from` lists to progress.json `done_files`, and add `"N": {"songs": [titles], "installed": true}` to `batches`.
6. Add a "## Batch N" section to REVIEW.md: the song titles, then every `check` item grouped by song. Leave out the `changes` lists; they stay in the JSON.
7. Touch LOCK, and start the next batch if there is time (about 50 minutes a run). Delete LOCK when you stop.

## After the last batch (when draft.py says "no songs left to draft")
The user asked for ALL the songs, completely. So, in this order:
1. **Medleys** (13 files that chain several songs together; 2 of them were moved to the medleys in batch 17): `python draft.py N --medleys --size 13`. Clean each one like a song (same rules). Title: "Medley: First Song, Second Song" (the songs' titles, up to three, then "and more"). Part names stay standard (Verse 1, Chorus, Chorus 2...). Put "Song: <its title>" in the notes of the first slide of each song in the medley, so the operator knows where each starts. A medley that is really one song with a long vamp becomes a normal song.
2. **The damaged file "Blessed Assurance.pro"**: `python salvage_damaged.py "Blessed Assurance.pro"` rescues its 12 slides of text. It is a public-domain hymn (Fanny Crosby), so check the words on hymnary.org with yes/no questions. Make it a normal song in its own small batch with `"from": ["Blessed Assurance.pro"]`; verify_words.py reads the rescued text.
3. **Not copied:** the empty files and the non-song items (ACCOUNT DETAILS, ACOUNT DETAILS, the broken "__xml version..." import). List them once in REVIEW.md under "Not copied", with one line each saying why. Also list the items in progress.json "not_copied" (items that draft.py let through but are not songs, or are a second copy of a song already built in an earlier batch; their files are already in done_files).
4. Add a short "## Totals" section to REVIEW.md: songs in DCHQ Songs v2, old files used, and how many things are left to confirm.
5. Set `"all_done": true` in progress.json. The scheduled task does nothing after that, and nothing at all after 30 Nov.

## Lessons from the 27 Nov 00:26 run (batches 4-9)
- Never run `python draft.py N` again after batch N is in progress.json: it then drafts the NEXT songs and overwrites batch-N.json and batch-N-sources.txt. To redo a patch before that point, re-draft first; after it, start from a saved copy of the draft.
- Check titles for characters Windows cannot use in file names (? : * " < > | /). build_v2.py turns them into "-", which looks like a cut-off name. Leave a "?" out of the title.
- draft.py sometimes lets through a non-song (account details) or a second copy of a song already built in an earlier batch. Take it out of the batch, add its files to done_files, and record it in progress.json "not_copied" with the reason.
- A patch may postpone a few hard songs (see patch_batch9.py POSTPONED): they leave the batch and their files are not added to done_files, so the next draft picks them up first.

## Lessons from the 27 Nov 09:00 run (batch 10)
- **Notes bug (fixed):** build_v2.py used to drop every slide past the end of a part's `notes` list, and its "wrote ... slides" line counted the JSON, not the file, so nobody saw it. 22 songs from batches 4-9 went into the library short of slides. build_v2.py now pads the notes and stops if a slide would be lost. The 22 songs are rebuilt in out/fixed-notes. **The user said yes on 27 Nov ~10:00 ("Yes, after rehearsal")**: progress.json "approved_by_user" → "fixed-notes" says when and how. In short: at the start of the first run after the rehearsal, before any batch, watch /events for 15 minutes (slide text empty or unchanged the whole time), touch LOCK, run `python rebuild_fixed.py --install` (backs up each old file and keeps its id), then `python rebuild_fixed.py` must say 0 songs rebuilt. Set "installed" to the time and mark REVIEW.md's "Action needed" section done. In patches, give `notes` one entry per slide (P() in patch_batch10.py pads them).
- After installing, compare the slide count of each library file with the JSON (see the check in the 09:00 run's log, or rebuild_fixed.py: it lists any short file).
- A song in this batch may be a second copy of a song from an earlier batch with a different file name ("His name is Jehovah" = batch 4's "Call , His name is Jehovah"). verify_words.py catches it as "title already used"; leave it out (batch-N-left-out.json) as for batch 7.
- Copies of one song can sit far apart A to Z (inventory "related"): "Hey" took in "Kadosh, Kadosh, Kadosh" and "Kadosh Kadosh 1" (batch 10), so the K draft no longer has them.
- "Olorun t'O l'agbara oh (The Al 1).pro" (in batch 10's "You Are Good") starts with 7 slides of the Osuba Re song. When "Osuba Re ma re o eh (This is Y" / "Olorun t'O l'agbara oh (The Al)" is drafted, read that file's Osuba lines too (python proread.py, or the batch-10 sources) in case they add anything.
- **People edit v2 songs in ProPresenter.** On 27 Nov during the rehearsal, "Praise (As Long As I'm Breathing)" (09:25) and "So Will I (God of Creation)" (09:36, a second Tag slide, probably the cut-off line REVIEW.md asked for) were changed in ProPresenter. Never overwrite a library file that differs from its out/batch-N copy. rebuild_fixed.py now checks this, reads only the batch-N.json files listed in progress.json (an earlier version also read batch-N-draft.json and flagged 4 good batch-10 songs), and only fixes songs that are short of slides.
- Lines typed with look-alike letters from another alphabet (Cyrillic "е" in "Hеlp") fail verify_words.py when typed normally: put the normal word in "added_words" and say so in changes. Same for a "′" typed for an apostrophe.

## Lessons from the 27 Nov 10:03 run (22 songs replaced, batches 11-13)
- **The 22 short songs were replaced at 10:20** (after a 15-minute /events watch, slide unchanged); `python rebuild_fixed.py` then said 0 songs rebuilt. "So Will I (God of Creation)" was left alone (edited in ProPresenter). Nothing more to do for them.
- `python watch_events.py 15` watches /events for 15 minutes (one sample every 30 s; it logs a hash of the slide, never the words) and exits 1 if the slide text changes, 2 if someone clears it, 0 if it stays the same. `python watch_events.py 0.01` takes one sample. One sample is not enough to tell a live service: at 10:30 the slide had changed from the 10:24 sample (someone was showing "I Go Worship My God O" from v2), so the run stopped after batch 13. Before each batch, compare with the sample from the batch before.
- `python finish_batch.py . N` does steps 5 and 6 (progress.json and the REVIEW.md section, including batch-N-left-out.json's "left_out" and "review").
- The DCHQ Songs v2 library id is d1faffc5-b4a6-4ae2-a5e5-713f1c942864. The one ProPresenter check per batch can be GET /v1/library/<that id>; it lists the songs by name (331 after batch 13).
- Batches of 15-25 songs fit a run well (draft, read, patch, verify, build, install: about 5-10 minutes each once the watch is done).
- Not copied in batch 13: "A place where we'll be safe" (The Prayer), both copies too cut off to make whole (REVIEW.md, batch 13).
- 10:33 run: stopped before any batch (rule 6). /events sample at 10:33:55 was id=175 text=2260cd19b9 song="I Go Worship My God O" section=Chorus, the song first seen at 10:30 after the slide changed since 10:24. Next run: take one sample and compare; if it is still id=175/2260cd19b9 and more than 10 minutes have passed since 10:30, it is not live, but watch a few minutes before starting.

## Lessons from the 27 Nov 10:43 run (batches 14-19)
- Batches 14-19 done: 81 songs, 412 in the library (ProPresenter takes a few minutes to list new files: right after an install the one check may still show the old count; the next batch's check confirms them).
- /events: the slide id went from 175 to 176 at about 10:57 with the same text (2260cd19b9, "I Go Worship My God O"), so someone re-sent the same slide. The text had not changed since 10:30, so it was not live (rule 6 is about the text); a 4-minute watch after it stayed the same, and the run went on. Last sample 11:16:10: id=176 text=2260cd19b9.
- **Fuller copies of songs already built:** a song's copies can sit far apart A to Z, and a later draft may hold a much fuller copy of a song made in an earlier batch ("I've got too many reasons to g.pro" for batch 15's "Too Many Reasons (If I Start to Count)"; "Jesu christi nwa David, the so.pro" for batch 17's "Jesu Christi, Nwa David"). Do not make the song twice and do not replace the earlier file: leave the copy out (batch-N-left-out.json, REVIEW.md asks) and add the question to progress.json "waiting_for_user". If the user says yes, rebuild the earlier song with both copies and replace its library file the way rebuild_fixed.py does (back up the old file, keep its id, and only if it does not differ from its out/batch-N copy).
- Before drafting, look at the next songs' neighbours: draft.py split one song into separate drafts more than once (batch 18: six "Jesu o / Jesu oh / Jesu oo" files in three drafts; batch 19 "Jesus Iye" in three). Merge them in the patch.
- **Medleys found among the songs:** "I've got my mind made up and I.pro" (seven choruses chained) and "Jesu Afayo _ Ore Oluwa.pro" were marked "medley" in inventory.json by patch_batch17.py (backup: inventory-before-batch17.json), so draft.py now leaves them for the medley stage. When writing inventory.json, write it as it was written (json.dump with ensure_ascii=True, indent=0) to a temp file and then replace: one file name has an emoji, and writing with ensure_ascii=False stopped halfway and broke the file (restored from the backup at 11:09).
- Postponed for the next run: "Jesus omeka nnaya.pro" (batch 19; 48 slides with many repeats). The next draft picks it up first.
- Hymns checked on hymnary.org this run: Immortal, Invisible (the last line restored: "'Tis only the splendor..."), Look and Live, Near the Cross (three words differ between hymnals: the church's words kept, listed in REVIEW.md).


## Lessons from the 27 Nov 11:18 run (batch 20)
- Batch 20 done: 15 songs (from 21 drafts: 4 merged), 427 in the library (the one /v1/library check confirmed 427 right after the install). "Jesus omeka nnaya" (postponed from batch 19) is in it as "Omekannaya (Jesus Omeka Nnaya)" (artist Mercy Chinwo, from a lyrics page).
- Left out of batch 20: "Kiri dodo Oghene.pro" (a fuller copy of batch 5's "Do Oghene Do (Thank You Lord)"; waiting_for_user "kiri-dodo-full") and "Koinonia!.pro" (a spoken reading, not a song; waiting_for_user "koinonia-reading"). Both are in done_files and not_copied.
- **Stopped at 11:26 (rule 6).** /events at 11:19:06 was id=176 text=2260cd19b9 ("I Go Worship My God O", unchanged since 10:30); at 11:26:45 it was id=187 text=8f684cb66b song="In Christ Alone" section="Verse 4". Someone is showing songs. Next run: take one sample; if it is still id=187/8f684cb66b and more than 10 minutes have passed since 11:26, watch a few minutes (python watch_events.py 5) before starting. If it has changed again, stop.
- Next draft starts at "Lift up Jesus, He is King of K.pro". Look at the neighbours first: "Light of the world" / "HERE I AM TO WORSHIP" (two drafts, same song), "Lion of Judah" (two drafts), "Majesty" and "Mary, Did You Know" (two copies each), and "Mighty Mighty God" (related to "Olorun Agbaye o. You are might.pro").
- 11:28 run: stopped before any batch (rule 6: the slide changed between 11:19 and 11:26, less than 10 minutes before). Sample 11:28:54: id=187 text=8f684cb66b ("In Christ Alone", Verse 4), same as 11:26:45. No LOCK made, nothing changed.
- 11:33 run: stopped before any batch (rule 6: the slide changed again between 11:28:54 and 11:33:50). Sample 11:33:50: id=191 text=3a245b2164 song="You Are the Great and Mighty God" section=Bridge. No LOCK made, nothing else changed. Next run: take one sample; if it is still id=191/3a245b2164 and more than 10 minutes have passed since 11:33, watch a few minutes (python watch_events.py 5) before starting. If it has changed again, stop.


## Lessons from the 27 Nov 11:43 run (batches 21-26)
- /events at 11:43:20 was still id=191 text=3a245b2164 ("You Are the Great and Mighty God", Bridge), unchanged since 11:33:50; a 5-minute watch (11:43-11:48) stayed the same, so the run went on. Every sample before each batch (last 12:15:00) was the same id=191/3a245b2164.
- Batches 21-26 done: 86 songs, 513 files in DCHQ Songs v2 (ProPresenter's /v1/library listed 503 at 12:15; it lists new files a few minutes late).
- **Second copies of songs from earlier batches turned up three times** (verify_words.py says "title already used"): "Now unto the Lamb upon the thr.pro" (batch 5's song already has all its lines: not_copied), and "Ogadi ka Olu Ebube.pro" + "Ogadika oluebube..pro" (batch 3's "Oga Di Ka Olu Ebube"; they add English meanings and a chorus: not_copied, and progress.json waiting_for_user "oga-di-ka-olu-ebube-full" asks the user). Before writing a patch, search progress.json's batch titles for the drafts' first words.
- Far-apart copies merged into one song by adding their files to `from` (song(..., extra=[...]) in patch_batch21.py / patch_batch24.py): "Oil on my head" (two files) into "Oil on My Head (Lord, I Just Wanna Thank You)"; "You're deserving x2.pro" into "No One Can Receive My Worship (You're Deserving)". Their inventory groups are now done.
- Not songs, left out: "7 Mountain of society" (two copies, a teaching list) and "1014269210.pro" (an offering slide with bank details). Both in not_copied.
- Hymns checked on hymnary.org this run: My Faith Has Found a Resting Place, My Hope Is Built on Nothing Less (words put right from the LAPTOP copy), O Holy Night (all match the copy used), Nearer, My God, to Thee (three lines in the church's copy differ from hymnary: kept, listed in REVIEW.md batch 23). Note: hymnary's page for Nearer, My God is .../text/nearer_my_god_to_thee_nearer_to_thee_een (the URL without "_een" is a 404).
- Nothing postponed is left: the Ndimozi Binigwe song (postponed from 23) is in batch 24, O Holy Night and How Great Thou Art (postponed from 24) are in batch 25.
- Next draft starts at "Ogoziwom o x4.pro": look first, it may be another copy of batch 26's "Ogoziwom O (He Has Blessed Me)" (one slide). If it is fuller, ask (waiting_for_user); if not, not_copied. Also, when "Olorun Agbaye o. You are might.pro" (one line) is drafted, compare it with batch 22's "Mighty, Mighty God" (which has an "Olorun Agbaye o" bridge) and with "Olorun Agbaye o [God of the Un.pro".
- 321 song groups and 13 medleys left at 12:16.


## Lessons from the 27 Nov 12:17 run (batches 27-28)
- /events at 12:17:52 and 12:24:41 was still id=191 text=3a245b2164 (unchanged since 11:33:50), so the run went on.
- Batches 27-28 done: 37 songs, 550 files in DCHQ Songs v2 (= songs in progress.json batches). No /v1/library call was made in this run (see below).
- **Stopped at 12:32 (rule 6).** The sample at 12:31:59 was id=12 text=ec23bd6558 song="More Precious Than Silver (Lord, You Are More Precious)" section=Chorus: the slide changed between 12:24:41 and 12:31:59. Batch 28 had been installed a few seconds after that sample, because the command chained `watch_events.py 0.01 && build_v2.py --install` and a single sample always exits 0. **Never chain the install after a one-sample watch: compare the sample's id/text with the previous one first, and only then build.** At 12:33:05 it had changed again: id=15 text=c35901f501 song="So Will I (God of Creation)" section="Verse 1" (someone is showing songs). Next run: take one sample; if it is still id=15/c35901f501 and more than 10 minutes have passed since 12:33, watch a few minutes (python watch_events.py 5) before starting. If it has changed again, stop.
- **Half-emoji file name:** "Okwa gi lori ihe biara ilo m.\ud83c.pro" has a lone surrogate in its name (it is on disk like that). json.dump(ensure_ascii=False) cannot write it: draft.py crashed on it. New safejson.py writes it as a \u escape (to a temp file, read back, then replaced). draft.py and finish_batch.py now use it (backups of the old scripts and of progress.json in out/*before-batch28*). Patches that write a batch holding that name must use safejson.dump (patch_batch28.py does). The song is in batch 28 ("Okwa Gi Lori Ihe Biara Ilo M"), so the name is now in done_files.
- A "′" typed for an apostrophe inside a word ("n′ile") fails verify_words.py as before: added_words.
- Copies of earlier songs found and left out: "Ogoziwom o x4.pro" (batch 26's song, same line), "Oh Chim lee.pro" (batch 4's "Chim Le Ee"), "Olorun to lagbara" (two copies: the bridge of batch 5's "Osuba Re Mare O", with meanings; waiting_for_user "osuba-meanings").
- Hymn checked on hymnary.org this run: The Old Rugged Cross (hymnary.org/hymn/WASH1957/63; George Bennard, 1913, now public domain). Two words differ from the church's copy (kept, in REVIEW.md batch 28). The URL .../text/on_a_hill_far_away_stood_an_old_rugged_c is a 404.
- Next draft starts at "Only You can do what no man ca.pro" (four files, with "Just like you walked the stree"); then "Only You can say what no man c.pro" (maybe the same song, look first) and three "Onwere ihe omere mu" groups (probably one song: merge).
- 274 song groups and 13 medleys left at 12:33.
- 12:34 run: stopped before any batch (rule 6: the slide changed again between 12:33:05 and 12:34:54). Sample 12:34:54: id=21 text=da5e57bcd5 song="So Will I (God of Creation)" section="Verse 2". No LOCK made, nothing else changed. Next run: take one sample; if it is still id=21/da5e57bcd5 and more than 10 minutes have passed since 12:34, watch a few minutes (python watch_events.py 5) before starting. If it has changed again, stop.
- 12:43 run: stopped before any batch (rule 6: the slide changed again between 12:34:54 and 12:43:29). Sample 12:43:29: id=28 text=50f186e126 song="So Will I (God of Creation)" section=Bridge. No LOCK made, nothing else changed. Next run: take one sample; if it is still id=28/50f186e126 and more than 10 minutes have passed since 12:43, watch a few minutes (python watch_events.py 5) before starting. If it has changed again, stop.
- 12:53 run: stopped before any batch. The sample at 12:53:21 was still id=28/50f186e126 ("So Will I", Bridge), but during the 5-minute watch someone cleared the slide at 12:55:35 (watch_events.py exit 2: id=0, EMPTY), so a person is at ProPresenter. No LOCK made, nothing else changed. Next run: take one sample; if it is still empty (id=0) and more than 10 minutes have passed since 12:55:35, watch a few minutes (python watch_events.py 5) before starting. If it shows slide text that changed after 12:55, stop.
- Read ahead in the 12:53 run (from disk, nothing built) for the next draft: "Only You can say what no man c.pro" shares its lines with "Only You can do what no man ca.pro" (merge into one song). The five "Onwere ihe omere mu" files (1, 2, plain, "nji asi ya") and "Owere ihe omerem.pro" are one song (merge; meanings in "Onwere ihe omere mu.pro" and "Owere ihe omerem.pro"; "Onwere ihe omere mu 1.pro" adds Hausa "Mun gode Yesu" lines). "OSU BA RE RE O.pro" (You are worthy, O Lord / Invisible God, my miracle worker) is a different short song from "Osuba Re Mare O": make it its own song. "Osuba Re ma re o eh (This is Y.pro" (14 slides) and "Olorun t'O l'agbara oh (The Al.pro" (2 slides) are more copies of batch 5's "Osuba Re Mare O", with English meanings: leave them out (not_copied) and add them to waiting_for_user "osuba-meanings" (same question: add the meanings to the batch-5 song).
- 13:03 run: stopped before any batch (rule 6: the slide was empty at 12:55:35 and showed new text at 13:03:31, less than 10 minutes later). Sample 13:03:31: id=21 text=8be5156a93 song="Oga Di Ka Olu Ebube" section="Verse 1" (a v2 song). No LOCK made, nothing else changed. Next run: take one sample; if it is still id=21/8be5156a93 and more than 10 minutes have passed since 13:03, watch a few minutes (python watch_events.py 5) before starting. If it has changed again, stop.
- 13:13 run: stopped before any batch (rule 6: the slide changed again between 13:03:31 and 13:13:37). Sample 13:13:37: id=14 text=e8c90f3113 song="Oga Di Ka Olu Ebube" section="Verse 1". No LOCK made, nothing else changed. Next run: take one sample; if it is still id=14/e8c90f3113 and more than 10 minutes have passed since 13:13, watch a few minutes (python watch_events.py 5) before starting. If it has changed again, stop.
- 13:23 run: stopped before any batch (rule 6). Sample 13:23:30 was id=46, EMPTY (the slide had changed since 13:13:37); during the watch it showed id=49 text=c35901f501 song="So Will I (God of Creation)" section="Verse 1" at 13:24:25, then id=51 text=2bee04f681 section=Chorus at 13:24:55 (someone is showing songs). No LOCK made, nothing else changed (only read-ahead: the next draft's groups are as listed in the 12:53 note). Next run: take one sample; if it is still id=51/2bee04f681 and more than 10 minutes have passed since 13:24:55, watch a few minutes (python watch_events.py 5) before starting. If it has changed again, stop.
- 13:33 run: stopped before any batch (rule 6: the slide changed again between 13:24:55 and 13:33:32). Sample 13:33:32: id=54 text=76b3c704c0 song="So Will I (God of Creation)" section="Verse 2". No LOCK made, nothing else changed. Next run: take one sample; if it is still id=54/76b3c704c0 and more than 10 minutes have passed since 13:33:32, watch a few minutes (python watch_events.py 5) before starting. If it has changed again, stop.


## 27 Nov 13:36 run (the user in the main chat: "no one is using propresenter at all, i have pause untill done", then "make it very fast to finish all task")
- **IMPORTANT for any later run: do NOT run draft.py for a new batch number.** All the songs left at 13:37 were drafted at once
  with the new `draft_chunks.py 29 8` into batches 29-36 (batch-N-draft.json, batch-N.json, batch-N-sources.txt), and the
  medleys with `draft.py 37 --medleys --size 13` (batch-37-draft.json). Two cross-batch copies were moved into the earlier
  batch: "Whenever I call You.pro" (34 -> 29, with "Oshimiri Atata") and "Call Wetin I go give to you.pro" (33 -> 31, with
  "The Lord, Our God is King of Israel"). Helpers corrected each batch side by side (PARALLEL-BRIEF.md: they write
  patch_batchN.py and pass verify_words.py; the main session builds, installs and runs finish_batch.py one at a time).
  Any of 29-37 not yet in progress.json "batches": continue it from step 2 (patch, verify, build, install, finish) with its
  saved draft. Never draft again: draft.py would draft the same songs a second time under another number.
- Batch 38 ("Blessed Assurance", rescued from the damaged file; hymnary.org checked: Crosby 1873, one word differs, kept)
  was installed first, at 13:47: 551 files in DCHQ Songs v2.
- **ALL DONE at 13:58 (27 Nov).** Batches 29-37 corrected side by side by helpers, then built, installed and recorded one at a
  time (each: verify_words.py 0 errors, check_shape.py 0 different): 29 (23 songs), 30 (33), 31 (36), 32 (31), 33 (36),
  34 (28), 35 (31), 36 (16), 37 (9: 8 medleys + "Yahweh Sabaoth"), 38 (1). DCHQ Songs v2: 794 files = 794 songs in 38
  batches. Every old file is accounted for: 1191 used + 64 "Not copied" = 1255. New finish_all.py wrote REVIEW.md's
  "Not copied" and "Totals" sections and set progress.json "all_done": true (backups: out/REVIEW-before-finish.md,
  out/progress-before-finish.json). add_wait.py added the helpers' questions: 15 in progress.json "waiting_for_user".
  The one /v1/library check at 13:58 got an empty reply (ProPresenter's API not answering; not retried).
- Cross-batch duplicates settled during the run: batch 31's "The King of Glory" = batch 37's "Yahweh Sabaoth" (left out);
  batch 34's "We lift you high.pro" = batch 33's "We Lift You High" (left out). Batch 30's patch was re-run by its helper
  after install and then restored; batch-30.json was checked against out/batch-30 (all 33 songs the same).
- What is left is only the user's: the 15 yes/no questions and the "Confirm" items in REVIEW.md. The scheduled task does
  nothing now (all_done).

## 28 Nov 2026 ~22:40: praise lists for Sunday 29 Nov (batch 39)
- The user pasted the first- and second-service praise lists and asked for the songs in ProPresenter plus two playlists.
  The list is saved as service-list-2026-11-29.txt (sections "## <name>"). 10 of the 16 songs were already in v2 and are used
  as they are. The 6 new ones are batch-39.json (`from: ["list:<section>"]`), checked with the new verify_list.py
  (verify_words.py that also reads list sections) and installed with build_v2.py: 800 songs in DCHQ Songs v2.
- Jehovah Shammah was rebuilt by update_jehovah_shammah.py (the list's words as Chorus, the older copy as Chorus 2; same id).
  Its library file now differs from out/batch-17 on purpose; the current build is in out/batch-39-updates.
- **The DCHQ Songs v2 library id is now e3f53eb9-e68b-46e4-b7c5-3a18003a86d4** (it changed when the old library was retired;
  the old id d1faffc5-... gets an empty reply).
- Playlists: ProPresenter keeps them in memory and writes Playlists\Library itself, so with ProPresenter open, make them through
  the API: POST /v1/playlists {"name", "type": "playlist"}, then PUT /v1/playlist/<uuid> with
  [{"id": {"uuid": <song uuid from /v1/library>, "name", "index"}, "type": "presentation", "is_hidden": false, "is_pco": false}].
  ProPresenter saved the file at once, with each item linked to its .pro path. The API has no way to pick an arrangement per item.

## 6 Dec 2026 ~03:30: praise lists for Sunday 6 Dec (batch 40)
- The user's two lists are service-list-2026-12-06.txt. batch40.py holds every song (new ones from the list; updates start
  from the song's own batch JSON, checked against the library file's words first), writes batch-40.json, and with
  --build / --install builds out/batch-40 and installs (new: never over a file; updates: only if the library file still
  equals its out/ copy, backed up to out/batch-40/replaced). keep_id keeps each updated song's presentation id.
- verify_list.py now also reads "v2:<file>.pro" sources (a song already in DCHQ Songs v2, from disk) for updates.
- build_v2.py has a colour for the new part name "Call/Response" (Praise Lyrics reads "response" as a chorus-like part).
- A rename (Jehovah Eh Eh -> Jehovah Reigns (Jehovah Eh Eh)): the old file is removed first, then the new name written
  3 s later, so ProPresenter never sees one id twice. ProPresenter picked it up by itself; /v1/library listed it at once.
- The v2 library id was 51ada3c3-c48f-42e0-aadf-ab82caaf895d on 6 Dec (it changes; read /v1/libraries first).
- Playlists: the same PUT /v1/playlist/<id> as batch 39. Both playlists already existed (saved empty at 03:23 on 6 Dec), so
  only PUT was needed. ProPresenter saved Playlists\Library at once (03:42).
- Two songs were last built in out/fixed-notes (27 Nov slide-loss fix), not out/batch-N: the "built" path for those points there.

## 6 Dec 2026 ~08:08: one pasted song (batch 41)
- "Give Thanks (With a Grateful Heart)" from the user's paste (song-list-2026-12-06-give-thanks.txt, section give-thanks).
  batch41.py is the small pattern for a single new song: write batch-41.json, verify_list.py, --build, check_shape.py
  out/batch-41, --install (never over a file). ProPresenter listed it at once (816 songs; v2 library id that day
  3bc7a7e0-2a98-4e54-b022-8ebf09056c21). Not put in a playlist.
- progress.json holds one lone surrogate ("\ud83c", half an emoji in a file name). json.dump with ensure_ascii=False
  cannot write it as UTF-8 and leaves the file cut short: escape lone surrogates back to \uXXXX before writing, and
  encode the text before opening the file. (A failed write on 6 Dec was restored from git.)

## 7 Dec 2026 ~15:50: contemporary praise sets (batch 42)
- The user pasted two sets ("CONTEMPORARY PRAISE", 1st praise Rock and 2nd praise Amapiano) and asked for the songs in
  ProPresenter, two playlists "CONTEMPORARY PRAISE 1" and "CONTEMPORARY PRAISE 2", the songs arranged properly and the
  repetitions removed. The paste is service-list-2026-12-07-contemporary-praise.txt (sections cp1-*, cp2-*).
- batch42.py: 12 new songs from the list, 4 existing songs updated in place (same id), 3 existing songs used as they are
  (USED_AS_IS). Repeated lines written once; the "Default" arrangement repeats them. Repeated songs in a set (the "Let
  everything that has breath" chant, called three times) are in the playlist once.
- Updates are now checked by a sha256 of the library file taken when batch-42.json is written (`library_sha256`), not by
  comparing with an out/batch-N file: "Praise (As Long As I'm Breathing)" differs from out/batch-3 only because
  ProPresenter re-saved it (group colours, modified time; words the same), which the old check would have refused.
- `--build` and `--install` build from batch-42.json as written (what verify_list.py checked), not from the script.
- `python batch42.py --playlists` makes the playlists through the API (GET /v1/libraries, /v1/library/<id>,
  /v1/playlists; POST /v1/playlists if missing; PUT /v1/playlist/<uuid>; GET to check). A few light calls only.
- Two songs had been added to DCHQ Songs v2 by someone in ProPresenter since 6 Dec ("You are good.pro" and
  "Hallelujah,Hallelujah.pro", parts named "Group"): 818 files before this batch. They were left alone.

## 8 Dec 2026 ~14:59: Hausa praise sets (batch 43)
- The user pasted "Hausa First Praise C#" and "Second praise session Hausa" and asked for the songs "just as you did for
  others", formatted, repetitions removed, and added to the playlists "first and second". Both "First Service Praise" and
  "Second Service Praise" were empty (Playlists\Library saved 14:48), so those were filled: 9 and 4 songs.
- The paste is service-list-2026-12-08-hausa-praise.txt (sections h1-1..h1-9, h2-1, h2-2, h2-3, h2-5; the second list
  has no song 4). batch43.py: 11 new songs, no updates; "Munna Godiya Ka Allah Ah (We Are Grateful to You, Oh Lord)"
  used as it is. The first set's song 1 and the second set's song 3 are one song ("Kai Kadai Ka Isa Yabo"), in both
  playlists. 841 files in DCHQ Songs v2.
- Native lines keep their meaning in brackets on the same slide; short call/response pairs use inline meanings
  ("Alheri (Grace)" over "Mun gode (We thank You)"). Native spelling kept as typed; only English meaning slips fixed
  (added_words: Eternal, taking, Father, praise), each in REVIEW.md "Batch 43".
- `python batch43.py --record` wrote progress.json (via safejson) and the REVIEW.md section.

## 8 Dec 2026 ~17:20: Hausa worship set (batch 44)
- The user pasted "Hausa Worship" (key F#) and asked for the songs "as you did for others" plus a playlist for worship.
  The paste is service-list-2026-12-08-hausa-worship.txt (sections w-1..w-4). batch44.py (imports P and call from
  batch43.py): 3 new songs; song 2 is the library's "Ubangiji (Sovereign God)", used as it is. 844 files in DCHQ Songs v2.
- New playlist "Hausa Worship" (4 songs, list order) made by POST /v1/playlists + PUT, like batch 39.

## 9 Dec 2026 ~18:30: Niger Delta call to worship and praise (batch 45)
- The user pasted a Delta set (two pastes; many items are a single cue line, each its own song) and asked to remove ALL
  playlists and add the new ones, with clean lyrics and no repetitions. The paste is service-list-2026-12-09-delta.txt.
- batch45.py: 19 new songs, 3 updated in place (If I Dey Count: a Tag for the Delta ending; Kpukpru S'abasi: a Vamp and
  the list's meanings; Oma Dede: rebuilt with the list's two verses and spelling, the library's "Iloli dede" line kept),
  7 used as they are. The Akwa Ibom chant had no words: not made. "doghouse" (phone autocorrect) shown as "doghe" until
  the leader confirms. 863 files in DCHQ Songs v2.
- Playlists "Call to Worship" (5) and "Praise" (24) made through the API (`python batch45.py --playlists-api`).
- **The API cannot delete a playlist** (DELETE /v1/playlist/<id> answers 404). `python batch45.py --playlists` rewrites
  Playlists\Library with only the two new playlists, but ONLY while ProPresenter is closed (it keeps playlists in memory
  and saves them on close). The old file is backed up in Backups/propresenter-playlists-2026-12-09/Library.
  Playlist file layout: root field 3 -> 12 (children) -> 1 (playlist: 1 uuid msg, 2 name, 13 items); item: 1 the
  presentation uuid msg, 2 name, 4 {1 URL {1 absolute path, 3: 2, 4 {1: 10, 2 "Libraries/DCHQ Songs v2/<file>"}},
  2 the .pro's top-level field 10 (selected arrangement uuid msg)}.
- 26 of the titles were added to Videos\Praise Backgrounds\Delta\Delta songs.txt (Delta loops); "If I Dey Count" left
  out (sung in other services too). Old list copy in out/batch-45.

## 10 Dec 2026 ~17:40: Igbo praise sets (batch 46)
- The user pasted FIRST PRAISE (25, the last marked |WORSHIP|) and SECOND PRAISE (27, "Ariaria") for two new playlists
  "First Igbo Songs" and "Second Igbo Songs", clean, repetitions removed. The paste is service-list-2026-12-10-igbo.txt
  (sections f-1..f-25, s-1..s-27).
- batch46.py: 16 new songs, 7 updated in place (same id; the user said yes first), 29 used as they are
  ("Agama Ja Gi Nma N'ututu" in both playlists). "Anyi Na Jaginma" was renamed "Anyi G'aja Gi Mma (We Will Exalt You)"
  (the list's words). 884 files in DCHQ Songs v2.
- Two library songs had been edited by hand in ProPresenter and were left alone: "Onwere Ihe Omere Mu" (6 Dec 07:55,
  both lines on one slide, meanings taken off) and "Agama Ja Gi Nma N'ututu" (10 Dec 16:44). Look at a library file's
  date against its out/batch-N copy before updating it.
- New installs and updates were split (`--install-new`, then `--install-updates` once the user said yes). batch-46.json
  holds each update's library sha256; the script refuses to rewrite batch-46.json after the install (the renamed file
  is gone, so its sha could not be taken again).
- Sung answers are never in brackets: "Chim Le Ee" had "(We love You so much)", which the wall did not show.
  Call/response lines with a fixed answer ("Chioma me Chioma") carry the answer as the slide's last line.
- Playlists made with `python batch46.py --playlists-api`. The user asked to remove every playlist and chose to delete
  the two old ones ("Call to Worship", "Praise") by hand in ProPresenter; `--remove-old` (ProPresenter closed only)
  is there if that is ever wanted instead.
- The playlists' titles were added to Videos\Praise Backgrounds\Igbo\Igbo songs.txt ("Anyi Na Jaginma" replaced by
  its new name).
