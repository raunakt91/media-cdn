# Ek Shloka learnings (append newest at the bottom)

## 2026-12-20: baseline and new format
- 23 reels so far, 5 followers. All stalled at 100–130 views (first test pool). Avg watch 7–9 s on 34–40 s reels (about 20–25% hold). Shares near zero.
- Winners (about 120–128 views, the only shares): 9.22 money worry, 2.48 mood swings, 2.22 grief, 3.21 feeling unseen, 6.6 2 a.m. overthinking. Losers (about 45): 6.35 meditation, 2.62 fixation, 18.78 "700 verses". 4.8 and 2.63 got 0 views (possibly held back).
- Visual format (3D, diorama, story) made no difference; topic and first line did.
- New format from Dec 20: phone or doors hook with the answer hidden as "??", head fake with crossed-out guesses, reveal chips, Sanskrit half-verse with karaoke highlight, end card with options, send line and tease. 26–33 s.
- Batch: 23_gita_16_21 (posted by hand Dec 20, https://www.instagram.com/reel/DhMqyasRSaT/), 24_gita_2_40 (Dec 21), 25_gita_6_17 (Dec 22), 26_gita_12_15 (Dec 23), 27_gita_3_35 (Dec 24). Last number used: 27.
- Accuracy review fixed 3.35: sv-anuṣṭhitāt means "well performed", not "shining"; svadharma is one's own duty, not achievements.
- Next test ideas: shorter (about 20 s) version of the best performer's angle; open on a moment, not a statement.

## 2026-12-21: run 1 of the daily maker (ek-maker)
- Data (lifetime, pulled 18:30 UTC): 24 reels. 16.21 "3 doors" (first phone/doors-format reel, posted by hand Dec 20, ~14 h old): 72 views, 66 reach, avg watch 7.0 s of 30.8 s (23%), 0 likes/shares/saves. No better than the old format so far.
- Best of the last 2 weeks: 2.22 grief 128 views, 8.9 s avg (~25% of 35 s), 1 share; 9.22 money/rent worry 125 views, 4 shares (best sharer); 2.48 good-day/bad-day 122 views, 5 shares; 3.21 "no one is watching" 124 views, 9.1 s avg (24%), 2 saves.
- Worst: 18.78 "700 verses" 43 views, 6.35 meditation 44, 2.62 fixation 48. Still held back at 0 views: 4.8 (Dec 12) and 2.63 (Dec 10). Early English-only reels (Dec 1–7) got 1–2 views each.
- Pattern: avg watch is stuck at 7–9 s whatever the length (26–38 s). Viewers decide in the first ~7 s, so the stakes line and the "??" question must both land by ~5 s. Shares still come only from personal, everyday stakes (money, grief, mood swings); a list/abstract hook (16.21's "3 doors") got none.
- KEEP: everyday personal stakes in the first line; "??" answer slot; native Hindi voices; send line naming a specific friend type.
- CHANGE: target 25 s (was 26–33). Question lands by ~4 s. End card held 0.4 s longer (build.py tail 1.8 → 2.2 s) so the options and tease can be read. Reveal chips moved up 60 px (page.html, 1000 → 940 px) after they grazed a 2-line subtitle. Reveals with an empty `word` now play as subtitle-only (no chip), so a 3rd spoken reveal doesn't stack a 3rd chip.
- BUILT: 28_gita_3_8 (Dec 25): procrastination, "remind me later" ×7 and one more reel; notifs hook; fake "first the mood, then the work"; reveals from both halves of 3.8. 25.1 s. Accuracy review PASS; context line added to caption (Arjuna wanted to give up action) and "gym" option swapped for household work.
- Note: 27_gita_3_35 (Dec 24) ends on "follow", not a tease, so the chain breaks there; 28 restarts it.
- TEASED, MUST BUILD NEXT: Dec 26 = "बुरी ख़बर आए, तो?" (when bad news comes). Planned verse: Gita 2.56 (duḥkheṣv anudvigna-manāḥ, steady in sorrow). Frame it as an everyday bad-news moment (a call or message), not a promise that pain goes away.
- TEST NEXT: compare 16.21 vs 24 (2.40) vs 25 (6.17) at 48 h for hold %; if the phone hooks don't beat 25% hold, try opening on the spoken question itself in the first 2 s ("क्या पिछली मेहनत बेकार गई?") with the phone as backdrop. Try one money/family-pressure topic per week (best sharer).
- Last number used: 28.

## 2026-12-22: run 2 (ek-maker)
- Data (lifetime, pulled 18:25 UTC): 26 media. 6.17 "screen time 7h 42m / sleep 5h" (33 s, ~5 h old): 9 views, avg watch 16.2 s = 49% hold (best ever, double the old ~24%), 2 comments (first comments in weeks). Tiny sample, but the signal is strong.
- 2.40 "फिर से Day 1" streak hook (26 s, ~17 h): 54 views, avg 3.6 s = 14% hold (worst ever). The streak hook loses people in the first 4 s. 16.21 "3 doors" (31 s, ~38 h): 106 views, 6.2 s (20%), 1 like, 0 shares; the list hook stalls at the test pool like the old format.
- Old best unchanged: 2.22 grief 128 views/8.9 s; 9.22 money 125/4 shares; 2.48 mood swings 122/5 shares; 3.21 unseen 124/9.1 s/2 saves. Still 0 views (held back): 4.8 (Dec 12), 2.63 (Dec 10). English-only Dec 1–7 reels: 1–2 views.
- Read: what held was a hook of hard, specific numbers about the viewer's own day (7h 42m vs 5 h sleep), shown on the phone and spoken at once. Generic "again/streak" and "3 doors/list" openings lose people. Length doesn't explain it: the 33 s reel held best, the 26 s reel worst.
- KEEP: phone + notifs hook, "??" slot, native voices, specific send line, 25–28 s target.
- CHANGE: every hook now opens on one concrete, specific detail on the phone (a number, a quoted message, a named sender), not a statement or a list. Hook voice line kept to ~3 s, so "??" is on screen by ~5 s (29 lands at 5 s). Stop using the `streak` hook.
- BUILT: 29_gita_2_56 (Dec 26): bad news. HR "हमें खेद है…" email plus Mom "कोई ख़बर?". Head fake "break down or feel nothing", answer "a third way: a mind not shaken in sorrow". 26.5 s. Accuracy review PASS. Applied its tweaks: reveal 2 now includes rāga (attachment), "steady wisdom" not "steady mind"; context line in caption.
- TEASED, MUST BUILD NEXT: Dec 27 = "रिश्तेदारों के ताने, तो?" (when relatives taunt you). Candidate verse: Gita 12.18–19 (samaḥ śatrau ca mitre ca tathā mānāpamānayoḥ, the same in honour and dishonour) or 6.7/6.9; check accuracy. Hook: a specific family-group chat message with a number (e.g. "शर्मा जी का बेटा: package 24 LPA").
- TEST NEXT: re-check 6.17 at 48 h. If the hold stays above 35%, copy its structure (two contrasting numbers) for 2 of the next 3 reels. Watch whether 29's quoted-message hook beats 25%.
- Last number used: 29.

## 2026-12-24: run 3 (ek-maker)
- Data (lifetime, pulled ~18:30 UTC): 30 media. Reach is falling, not growing, for the new format: 16.21 "3 doors" 106 views (6.2 s of 30.8 s, 20%); 2.40 streak 57 views (3.7 s of 26 s, 14%); 6.17 screen time only 20 views at ~53 h (9.0 s of 33 s, 27%, down from 49% at 5 h; 2 comments). 12.15 "someone said one thing" (posted Dec 24 01:41 UTC, ~17 h): 0 views/0 reach reported, yet avg watch 14.8 s, so either insights lag or Instagram is holding it back. 3.35 (posted 13:42 UTC today): 0 so far (too new).
- Unplanned extra post Dec 23 01:23 UTC, Gita 6.40 "सुनो, प्रिय। जो भलाई करता है…" (not from this queue): 130 views, 106 reach, 4 shares, 6 likes, 5.8 s avg. Old "warm direct address" style still reaches the ~120 test pool and gets shares.
- Old best unchanged: 2.22 grief 128/8.9 s; 9.22 money 125/4 shares; 2.48 mood swings 122/5 shares; 3.21 unseen 124/9.1 s/2 saves. Held back at 0 views: 4.8 (Dec 12), 2.63 (Dec 10), now possibly 12.15.
- Read: the phone/"??" format holds better per viewer when the hook has hard numbers (6.17 27%, vs 14–20% for streak/list hooks), but Instagram is giving these reels fewer test views than the old format (20–106 vs ~120). Shares still come only from money/grief/mood/"be kind" topics. Not enough data yet to blame the format itself; 12.15 and 3.35 at 48 h will tell.
- KEEP: numbers-on-phone hook, "??" slot, native voices, specific send line, tease chain, ≤30 s.
- CHANGE: hook voice line must be ≤4 s (spoken numbers like "₹79,900" take 2 s alone; say round words like "24 लाख" and leave exact figures on the phone). Hold every reel to ≤30 s by cutting the 3rd reveal before cutting anything else (31 went 33.3 → 29.0 s this way). Head fakes must strike only what the verse actually rejects (accuracy review: Gita does not reject quietly bearing a taunt; it rejects inner disturbance).
- BUILT: 30_gita_12_18 (Dec 27, the teased "relatives' taunts"): family-group "शर्मा जी के बेटे का package 24 LPA" + "और तुम्हारा कब होगा?"; fake "hit back / stew inside"; reveal "मान-अपमान में सम". 27.9 s. 31_gita_2_70 (Dec 28): new-phone launch ₹79,900 + "1 year ago: new phone!" memory; fake "just this one, then peace"; reveal "समुद्र जैसा मन". 29.0 s. Money/wanting topic = this week's money test. Accuracy review: 30 FAIL→fixed (fake, q, reveals), 31 PASS (q and reveal 1 tightened).
- TEASED, MUST BUILD NEXT: Dec 29 = "रात 11 बजे बॉस का मैसेज, तो?" (boss texts at 11 p.m.). Candidate verses: 2.50 (yogaḥ karmasu kauśalam), 3.19 (asakto hy ācaran karma), 18.47; check accuracy and avoid any "ignore your boss" framing.
- TEST NEXT: re-check 12.15 and 3.35 at 48 h. If both stay under ~30 views while hold is OK, test one reel in the warm direct-address style of the 6.40 post (open on "सुनो…" spoken to the viewer, phone as backdrop) to see if test-pool size recovers.
- Last number used: 31.

## 2026-12-25: run 4 (ek-maker)
- Data (lifetime, pulled ~18:25 UTC): 29 media. Two new-format reels in a row are getting no distribution: 12.15 "someone said one thing" (~41 h old) still 0 views/0 reach, though avg watch reads 14.8 s; 3.35 "everyone else's wedding/promotion" (~29 h) 0 views, 0 reach, 0 watch time. Same pattern as the old held-back reels 4.8 and 2.63 (0 views but non-zero watch time). 3.8 (Dec 25) posts tonight; no data yet.
- Earlier new-format reels: 16.21 "3 doors" 106 views (6.2 s, 20%); 2.40 streak 57 (3.7 s, 14%); 6.17 screen time 20 views (9.0 s of 33 s, 27%, 2 comments). Unplanned Dec 23 warm-address post 6.40 "सुनो, प्रिय…" 130 views, 106 reach, 4 shares, 6 likes (5.8 s): best reach and shares of the week.
- Best of the last 2 weeks: 6.40 warm address 130 views/4 shares; 2.22 grief 128/8.8 s; 9.22 money 125/4 shares; 3.21 unseen 124/9.0 s/2 saves; 2.48 mood swings 122/5 shares. Worst: 3.35 and 12.15 (0), 6.17 (20), 2.40 (57).
- Read: the Dec 24 trigger is met (12.15 and 3.35 both under 30 views at 30–40 h). The only post of the week that reached the full ~120 test pool and got shares spoke directly and warmly to the viewer ("सुनो, प्रिय"). Possible causes of the zeros (unknown, can't see from the API): repeated identical template/music across reels being treated as low-originality, or a delivery hold on the account. Not enough data to tell; changing one variable at a time.
- KEEP: everyday stakes, phone notifs with two contrasting numbers (boss deadline 9 a.m. vs alarm "7 घंटे 26 मिनट बाकी"), "??" slot, native voices, send line, tease chain, ≤30 s.
- CHANGE (test): 32 opens with the narrator speaking directly and warmly to the viewer ("सुनो।" + तुम register through the reel), copying the 6.40 post's opening. Compare its reach at 24–48 h with 12.15/3.35 (0) and 6.40 (130).
- BUILT: 32_gita_2_50 (Dec 29, the teased "boss texts at 11 p.m."): fake "panic all night / rush it carelessly"; reveal "सम मन" → "कर्मों में कुशलता" (samatva as yoga, from 2.48). 29.3 s; hook voice 4.4 s (slightly over the 4 s rule, "??" on screen at 4.6 s). Accuracy review PASS after fixes: send line said the friend's *phone* stays at the office (meant unreachable) → "दिमाग़"; reveal 2 now ties yoga to samatva; sk.en adds "(of evenness)"; q.en "Think".
- FIX: render.js no longer crashes with EPIPE when ffmpeg's -shortest ends a few frames before the last frame (the mix was 0.09 s shorter than the timeline).
- TEASED, MUST BUILD NEXT: Dec 30 = "मैसेज seen, पर जवाब नहीं, तो?" (left on read). Candidate verses: 2.14 (mātrā-sparśās tu… tāṁs titikṣasva), 6.5 (uddhared ātmanātmānam), 12.13–14; check accuracy and don't frame it as "ignore people".
- TEST NEXT: if 32 (warm address) reaches ≥80 views at 24 h while 3.8 and 29 stay near 0, make the direct "सुनो" address the default opening, and try one reel with a different music bed / background to test the originality theory. If 3.8 and 29 also sit at 0, tell Raunak the account may be under a reach restriction (check Account Status in the Instagram app).
- Last number used: 32.
