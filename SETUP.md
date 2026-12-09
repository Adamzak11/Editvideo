# Setup edit video dengan Claude Code

| Tool | Guna untuk | Cara install |
|---|---|---|
| FFmpeg | potong, cantum, encode video/audio | `sudo apt install ffmpeg` / `brew install ffmpeg` |
| Whisper | transcribe + timestamp perkataan (caption) | `pip install -r requirements.txt` → `python3 scripts/transcribe.py video.mp4` |
| HyperFrames | motion graphic HTML → video | `npm i -g hyperframes` (skill dah ada dalam `.claude/skills/`) |
| Remotion | motion graphic React → video | `cd remotion && npm install && npx remotion studio` |
| FilmCraft | editor ala Premiere Pro (GUI) | Download app desktop, install kat komputer sendiri |

Nota:
- Remotion percuma untuk individu / syarikat ≤3 orang.
- `remotion/remotion.config.ts` guna Chrome yang sedia ada dalam cloud container; kat komputer sendiri Remotion download Chrome sendiri.
- Skill Claude (`.claude/skills/`): HyperFrames (`hyperframes`, `hyperframes-cli`, `reverse-any-video`, `style-sampling`, ...) dan Remotion (`remotion-*`). Untuk tiru gaya video lain, bagi link/fail video dan suruh Claude "analyze frame by frame".
