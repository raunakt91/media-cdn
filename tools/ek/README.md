# Ek Shloka reel maker

Makes the @ekshloka reels: a Hindi narration of one everyday problem, Krishna's answer hidden as "??", a head fake, the reveal, then the verse in Sanskrit, an end question, a "send this to…" line and a tease for the next reel. Renders 1080×1920 MP4s, 25–33 s.

Read `CONTENT_GUIDE.md` (repo root) first. Rules that matter most here:
- Every Sanskrit line, transliteration and translation must match the Gita Press text exactly. Wrong verses hurt the account and religious sentiment. Before queueing, have a separate agent check each new verse (text, IAST, Hindi/English meaning, and whether the everyday framing misrepresents the verse).
- Never draw Krishna or any deity. Symbols only (peacock feather and flute, diya, lotus, temple), which the page already does.
- Narration voice must be a native Hindi voice (Swara for narration, Madhur for the Sanskrit). Never an English voice reading Hindi.
- No fear bait, fake urgency, "share or bad luck", or false promises.
- Don't spend money from Raunak's paid accounts (Composio wallet, Everygen credits) without asking him. This pipeline is free.

## 1. Analyse what is working

Use Composio `INSTAGRAM_GET_IG_USER_MEDIA` (account alias `ekshloka`, ig_user_id `me`, limit 50) with fields
`id,timestamp,permalink,caption,insights.metric(views,reach,saved,shares,likes,comments,total_interactions,ig_reels_avg_watch_time)`.
Process the saved result with `COMPOSIO_REMOTE_WORKBENCH`. For each reel, compare views, reach, avg watch time vs reel length (hold %), shares and saves per 100 reach, and comments.

Baseline as of Dec 20, 2026: every reel stalled at about 100–130 views, Instagram's first test audience. Avg watch was 7–9 s on 34–40 s reels. Shares came only from everyday-stakes topics (money worry 9.22, mood swings 2.48, grief 2.22, feeling unseen 3.21, 2 a.m. overthinking 6.6). Abstract topics stopped at about 45 views (6.35, 2.62, 18.78). The Dec 20 to 24 batch (16.21, 2.40, 6.17, 12.15, 3.35) is the first in this phone-hook format.

Decide what to change from the data, not taste: topics and hooks that held viewers or got shares get more of the same angle; weak hooks get rewritten; lengths move toward whatever holds best. Record each run's findings and decisions in `tools/ek/LEARNINGS.md` (append, dated), so the next run builds on them.

## 2. Write scripts

One JSON per reel in `scripts/`, named `<NN>_gita_<ch>_<v>.json` (NN keeps counting up; the last used is noted in LEARNINGS.md). Copy an existing script as a template. Fields:
- `id`, `date`, `verse`, `hook` (`doors` | `streak` | `screentime` | `chat` | `stories` | `notifs`). `notifs` is the general one: set `clock`, `notifs` [{icon, title, text}] and `hookText`. Other hook types can be added to `page.html` (`buildProp` and `animPhone`).
- `flash` (the silent turn card, use `<br>`), `slot` (the answer that replaces "??"), `opts` (2–3 tap-style answers on the end card).
- `lines`, in order: `hook`, `q`, `fake` (with `strike`: words to cross out), `turn` (not spoken), 1–3 `reveal` (with `word`), `sk` (`sa` half-verse, `tr`, `hi`, `en`), `end` (`hi`, `en`, `send`, `send_en`, `tease`, `tease_en`).
Keep spoken lines short: the whole reel should land at 25–30 s.

## 3. Voice (free, remote)

This workspace can't reach the voice service, so the voices are made in Composio's remote workbench and brought back in chunks:
1. `python3 make_jobs.py scripts/<new>.json ...` prints a base64 job list.
2. Paste `remote_tts.py` into `COMPOSIO_REMOTE_WORKBENCH`, with `JOBS_B64` replaced. It prints the chunk count N.
3. For each i in 0..N-1, call the workbench with `print(f"CH{i}:" + B[i*CH:(i+1)*CH] + ":END")` and `_save_result_to_file: true`. Several calls can go in one message.
4. `python3 assemble.py <the saved result files>` writes `vo/<id>_<line>.wav`.

## 4. Render

`python3 build.py scripts/<id>.json [...]` builds the timeline from the voice lengths, mixes music, sound effects and voices, and renders with Playwright into `out/<id>.mp4` (about 4 min per reel). Check stills first with `STILLS=1,5,12,20 python3 build.py scripts/<id>.json` (written to `prev/`). Look at every reel before queueing: text overlaps, Sanskrit fits on two lines, the subtitles match the voice.

## 5. Queue

Copy `out/<id>.mp4` to `ek/<id>.mp4` and append entries to `ek/queue.json` (`indent=1`, `ensure_ascii=False`): `{date, ref: <id>, video_url: https://raw.githubusercontent.com/raunakt91/media-cdn/main/ek/<id>.mp4, caption}`. One per date, no gaps. The poster posts at 8:40 am Toronto on even dates and 8:40 pm on odd dates. The caption must contain `Bhagavad Gita X.Y` (the poster's duplicate check) and follow the caption layout of the recent entries. Commit and push to main.
