# Patches Catalog

The catalog of *New Super Mario Bros. Wii* mods that [Reginald](https://github.com/Developers-Collective)
offers in its Patch Manager: where each mod comes from, how it installs, and the
Reginald patch definition that goes with it.

Reginald reads one file: [`catalog.json`](catalog.json). It is **generated** from
[`entries/`](entries) - one file per mod - by `scripts/build_catalog.py`, which runs
on every push. Never edit `catalog.json` by hand.

> **Every quarter: the update check.** Hosted copies do not update themselves.
> On the 1st of January, April, July and October the *Upstream check* workflow
> opens an issue, "Update check: hosted mods (YYYY-MM)", listing every hosted mod
> whose author may have moved on, and every GameBanana mod with a newer file
> there. Work through it and close it - the catalog is only as current as that
> issue. Nothing is downloaded or changed by the workflow itself.
>
> The rule behind it: a mod is **linked directly** wherever Reginald can download
> the zip itself (GitHub, GameBanana, SourceForge, archive.org - all with byte
> ranges); everything else is **repacked as a zip and hosted here** as a release,
> with its origin in `source.upstream`. The player is never sent to a web page to
> download a mod.

## How a mod gets to the player

Every entry answers two questions.

**Where the mod comes from** (`source.type`):

| Type | When | Download |
|---|---|---|
| `hosted` | Mods no longer worked on, Newer itself, mods whose authors share them only where a program cannot download from (MEGA, Google Drive), and mods on GameBanana. | A release asset of this repository, or a host Reginald downloads from directly (`source.host`): the old SourceForge catalog, the archive.org mirror the Horizon wiki links, or GameBanana's own file (`source.page`, `metadata.gamebanana`). |
| `linked-release` | Mods whose authors publish releases. | The author's own release asset. |
| `linked-source` | Mods kept only as a repository (tags, no release files). | GitHub's archive of the pinned commit. |
| `external` | Mods still worked on whose only download is a page a program cannot use (MEGA, Google Drive, a mod's own site). | The player downloads the file on `download.page`; Reginald installs it after checking it against `download.sha256`. |

A hosted copy of a mod whose author still works on it names the author's page
(`source.upstream`) and when it was last looked at (`source.checked`). Every quarter
the *Upstream check* workflow opens an issue listing the ones due; a new version is
published with `scripts/publish_hosted.py`, and `scripts/check_upstream.py --mark <id>`
records the check.

A mod from GameBanana carries `metadata.gamebanana` (its mod and file ids) and is
checked without anyone looking: GameBanana's API lists the mod's files, and one
added after ours is a new version. A zip on GameBanana is linked directly
(`download.url` is `https://gamebanana.com/dl/<file>`, checked against GameBanana's
own `download.md5`); a .rar or .7z is repacked as a zip and hosted here, since
Reginald installs zips only. GameBanana answers programs whose user agent is
`Reginald` and refuses Python's own.

A linked entry is **pinned** (`source.tag` / `source.commit`). The daily
*Resolve linked mods* workflow looks for newer releases or tags and opens a pull
request that moves the pin; the new version reaches players when it is merged.

A `linked-source` mod also has a **file list**, `files/<id>.json`: the files in
GitHub's archive of its pinned commit, with their sizes and CRC-32. Those archives
send no byte ranges, so without it Reginald could only update or repair the mod by
downloading it whole; with it, Reginald fetches just the files that differ, one by
one from raw.githubusercontent.com. The resolver writes the list whenever it moves a
pin (`scripts/list_files.py` by hand); the build adds it to its entry as
`download.files` with its sha256, and leaves out a list made for another commit.

**A mod without a Riivolution XML of its own** - game folders or an extracted disc
in a zip, a single level, an asset swap whose XML only replaces files by name - is
laid out by its entry: `mod.map` lists where its files go, `{"from": <path in the
download>, "to": <disc path>}`. `to` is a file (`/Stage/08-03.arc`), a folder
(`/Object`), or `/` for a game data root, of which only the game's own folders are
taken (Stage, Object, Sound, Layout, EU, US...; not a `Stage_backup`). `mod.folder`
is then a plain folder name, and Reginald writes the XML.

`reginald`: the oldest Reginald that can install the entry, as `"0.96.7"` - set on
every entry that uses something newer builds added (`mod.map`, category `assets`).
Reginald shows such an entry with "Needs Reginald 0.96.7" until it is updated; builds
older than the field refuse it at install with a plain message, nothing downloaded.

**Where the Reginald patch definition comes from** (`definition.type`):

| Type | Meaning |
|---|---|
| `in-mod` | The mod's download carries it, at `definition.path`. |
| `hosted` | A small zip of its own (`definition.url`, checked against `definition.sha256`) - a fix ships without re-uploading the mod. |
| `generated` | Reginald writes a bare `main.xml` with the entry's `base`. |

## Versions

`version` is the author's own, shown as is. `revision` counts our repacks of a
hosted mod (Newer `1.30` with revision 1 is `1.30-1`). `date` orders versions -
version strings are too inconsistent between authors to be compared.

## Categories

`category`: `mod` (a mod to play), `demo` (an unfinished release), `base` (a base to
build mods on - NSMBWer+, PropelParts, NewerGEM), `ongoing` (a mod in development,
listed without a download), `assets` (an asset swap: new characters, backgrounds,
objects or music, no levels of its own - Reginald installs it on top of the game's
levels, copied into its own Stage folder, so they are edited and test-played with the
swap's look and the game's own stay untouched). `length`, from the Horizon wiki:
`short` (1-2 worlds), `medium` (3-5), `long` (6-7), `full` (8+), or `null`. Only mods
with levels are listed, and asset swaps: a practice tool or a code-only mod has
nothing to edit.

An `ongoing` entry has `source.type` `none` and no `download`, `mod` or `definition`.
Reginald shows it with an Open Page button for its first page in `links` (`website`,
`page`, `announcement`, `wiki`, `video`, `discord`), or a disabled In Development
when it has none. When it is released, it becomes a normal entry. Every value in
`links` is an https address.

`listed`: where the mod is known from - `wiki` (the Horizon wiki's list of mods, or a
page of its own there), `discord` (posted on the NSMB Hacking Domain or Horizon
servers), `github`, `archive` (the archive.org mirror the wiki links), `gamebanana`
(GameBanana's NSMBW mods, category 4392). Reginald shows
these, with the kinds other than `mod`, as the mod's categories.

## Icons

`icons/<id>.png` is the mod's icon in Reginald's Patch Manager: a PNG of at most
128 x 128 pixels and 256 KB. Reginald shows it in a 2:1 box (76 x 38 and 48 x 24), the
shape of a title logo, so 128 x 64 is the size to make. The build adds it to its entry
with its sha256 - the entry itself needs no change. Reginald fetches an icon once and
again only when its sha256 changes; a mod without one shows its initials.

`scripts/extract_icons.py` makes them from the mods themselves: the title logo in
`openingTitle.arc`, read from the release zip with range requests, cropped and scaled.
For a mod hosted where no program can download (`external`), give it the file:
`--local <id>=<zip or folder>`.

## Memory

`metadata.archive_memory` is the size of the game's archive heap with the mod, in MB:
the memory every file of a level is loaded into, 18 in the game and 20 in Newer and
most mods, which enlarge it through a `<memory>` patch in their Riivolution XML.
`metadata.fixheaps_off` is true when the mod's code turns off the reserve of about
3.85 MB the game keeps at every course start (Kamek mods do), false when the mod keeps
it; left out when the code cannot show it. Reginald writes both into the definition's
*Archive Memory Size* plugin at install, for its memory estimate.
`scripts/scan_memory.py --write` reads them from each release (only the XML and the
code files, with range requests); Reginald's *Import Game Data* measures them in the
running game, which settles the ones left out.

## Test-plays

`metadata.full_boot: true` marks a mod whose code needs the whole boot of the game:
Reginald's test-plays otherwise skip the Wii Strap screen once a test save exists, and
part of the boot with it. Reginald turns the definition's *Full Boot for Test-Plays*
plugin on at install. Prankster Comets needs it (its level intro plays a sound loaded
only in that part of the boot), and so does Super Mario Bros. Extreme Adventure (a
null read in `nw4r::snd::SoundArchive::ReadSoundInfo`); add any other mod that shows an
"Invalid read" warning in a test-play and not in plain Dolphin.

## Corrections

A mod whose Riivolution XML is not well-formed - an unclosed quote, a tag left open -
does not load in Dolphin at all. It is corrected in the mod itself and published here
as a new `revision` (`scripts/publish_hosted.py`), every other file unchanged: installs
offer the update, which fetches the XML alone. `scripts/scan_memory.py` reports the
XMLs that do not parse.

## Releases

One release per hosted mod version, tagged `<id>/<version>-<revision>`, with two
assets: the mod, and its definition alone. `scripts/publish_hosted.py` makes one
and updates the entry.

## Adding or changing a mod

Edit or add `entries/<id>.json` and open a pull request; the *Catalog* workflow
checks it. The fields are described in `scripts/build_catalog.py`. Notes on
values that were measured rather than known are in [`REVIEW.md`](REVIEW.md).

## Ownership

Every mod belongs to its authors, named in its entry. Mods are hosted here only
where they are no longer maintained or not on GitHub, and always with credit and
a link to their origin. Authors who want a mod changed, linked instead of hosted,
or removed: please open an issue.
