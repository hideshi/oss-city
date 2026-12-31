# OSS City

[日本語](README.md)

![Git City](docs/en/git.png)

[▶ Watch the promo video (MP4, Japanese captions)](docs/oss-city-promo.mp4)

**Open a city:** [Git](https://hideshi.github.io/oss-city/en/git.html) · [SQLite](https://hideshi.github.io/oss-city/en/sqlite.html) · [Zeptun](https://hideshi.github.io/oss-city/en/zeptun.html)

OSS City shows the internals of an open source project as a 3D city. Areas become districts, parts become buildings, and connections become roads. There are three ways to use a city: look around it, follow a typical operation as a truck drives its route, or build it one building at a time while reading the explanations.

You give an AI a repository, it reads the source and writes a "map", and a script turns the map into a single HTML file.

- `skills/oss-map/` the skill that analyzes a repository and writes a map (the skill text is in Japanese)
- `skills/oss-tour/` the skill that guides you through a map one piece at a time (in Japanese)
- `.claude/skills/` entry points so that Claude Code finds the skills automatically
- `.agents/skills/` entry points so that Codex, Cursor and Antigravity find the skills automatically
- `scripts/build.py` checks a map, resolves line numbers, and bundles everything into one HTML file (Python standard library only; its messages are in Japanese)
- `viewer/city.html` the template for the 3D city (loads three.js 0.180.0 from a CDN)
- `viewer/puzzle.html` the earlier version. `--view puzzle` gives a flat jigsaw puzzle (Japanese only)
- `docs/` the built cities, in Japanese (`git.html`, `sqlite.html`, `zeptun.html`) and in English (`docs/en/`). They run by just opening them in a browser
- `maps/sqlite/` the map of SQLite (129 places, 3 operations)
- `maps/git/` the map of Git (177 places, 5 operations, v2.98.0)
- `maps/zeptun/` the map of [Zeptun](https://github.com/Noisemux/zeptun) (99 places, 5 operations). A trial on newly published Zig code that has not a single comment line
- `maps/<name>/en/` the English text for each map

## Turn another project into a city with an AI coding tool

Clone this repository and open the folder in Claude Code, Codex, Cursor or Antigravity. Give it the URL of the target repository and ask it to turn that project into a city; `oss-map` then becomes a candidate for automatic selection. To be sure it is used, name it explicitly: `/oss-map` in Claude Code, Cursor and Antigravity, or `$oss-map` in Codex. Pasting this repository's URL into a chat does not load its skills. The skill writes the map text in Japanese unless you ask for another language.

## Rebuild the cities in this repository

```
git clone https://github.com/sqlite/sqlite
git -C sqlite checkout ad7e236b4ce94f315ffb04037a70b5d533b3656a
python3 scripts/build.py maps/sqlite sqlite -o docs/en/sqlite.html --lang en --alt ../sqlite.html

git clone https://github.com/git/git
git -C git checkout v2.98.0
python3 scripts/build.py maps/git git -o docs/en/git.html --lang en --alt ../git.html

git clone https://github.com/Noisemux/zeptun
git -C zeptun checkout ec93fcc
python3 scripts/build.py maps/zeptun zeptun -o docs/en/zeptun.html --lang en --alt ../zeptun.html
```

The build script checks that the cited files and symbols exist, that every link has a target, that each board has no holes or overlaps, that every piece connects to a piece placed before it, and that every step of an operation goes to a real building. It does not check that the explanations are correct.

## Languages

The maps were written in Japanese. A translation lives in `maps/<name>/<language>/` and holds only the text (names, roles, explanations, link descriptions, operation steps), keyed by the same ids. Positions, source references and links come from the original map, so a translation cannot drift from it in structure. `--lang en` swaps the text in, and the build stops if a piece is missing or its links do not match. `--alt` adds a link to the page in the other language.

The English text was translated from the Japanese by AI. Technical terms were matched to the ones each project uses, but the translation has not been reviewed by a native speaker.

## Recommended models

For writing maps (`oss-map`), Claude Opus 5.6 or Claude Fable 5.2 is recommended. Both models were asked separately to write the map of Zeptun, which has no comments, from scratch. Both passed the checks and, as far as spot checks went, were equally correct. Other models have not been tried.

## Limitations

- A city replays fixed routes. It does not compute the internal state of the software it describes.
- The explanations and routes were written by AI. The main points were compared with the source, but the full text has not been verified.
- The map of Zeptun has not been reviewed by its author. It covers only the main Linux paths; the macOS and Windows code is not included.

## License

MIT License. See [LICENSE](LICENSE). Each project the maps describe (SQLite, Git, Zeptun) is under its own license. This repository does not contain their code.
