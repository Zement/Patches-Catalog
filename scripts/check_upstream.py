"""Hosted mods whose authors are still at work: which are due for an update
check (Zement, G-c Reply 11 - "check manually for updates each 3 months or
so").

    python scripts/check_upstream.py              # the list, as Markdown
    python scripts/check_upstream.py --mark <id>  # checked today

A hosted entry with `source.upstream` (the author's own page - MEGA,
GameBanana, a website) is a copy of a mod that may move on without us. Its
`source.checked` is the last time someone looked; after DUE_DAYS it is due.
The quarterly *Upstream check* workflow opens an issue with this list.

A mod from GameBanana (`metadata.gamebanana`: {mod, file}) needs no one to
look: GameBanana's API lists the mod's files, and a file added after ours -
or ours gone - is a new version. Those are listed on their own, every
quarter, without a `--mark`. Downloads from GameBanana are linked directly
(E-c2.0, Zement Reply 6/7), its .rar/.7z repacked and hosted here.
"""

import datetime
import glob
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUE_DAYS = 80          # a quarter, give or take: the workflow runs every 3 months
#: GameBanana refuses Python's own user agent (403); Reginald's is welcome
USER_AGENT = 'Reginald'
GAMEBANANA_API = ('https://gamebanana.com/apiv11/Mod/%d'
                  '?_csvProperties=_sName,_sVersion,_sProfileUrl,_aFiles')
SAME_UPLOAD = 3600     # seconds: files added this close together are one release


def entries():
    for path in sorted(glob.glob(os.path.join(ROOT, 'entries', '*.json'))):
        yield path, json.load(open(path, encoding='utf-8'))


def gamebanana(mod_id):
    request = urllib.request.Request(GAMEBANANA_API % mod_id, headers={'User-Agent': USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def gamebanana_news(e):
    """None when the mod is as we have it, else what changed (Markdown)."""
    ours = e['metadata']['gamebanana']
    mod = gamebanana(ours['mod'])
    files = mod.get('_aFiles') or []
    mine = [f for f in files if f['_idRow'] == ours['file']]
    if not mine:
        return 'our file %d is gone; files now: %s' % (
            ours['file'], ', '.join(f['_sFile'] for f in files) or 'none')
    # Within an hour of ours: the same upload (a variant, a music pack)
    newer = [f for f in files if f['_tsDateAdded'] > mine[0]['_tsDateAdded'] + SAME_UPLOAD]
    if not newer:
        return None
    return 'newer: %s (version %s)' % (', '.join(
        '%s, %s' % (f['_sFile'], datetime.date.fromtimestamp(f['_tsDateAdded']))
        for f in newer), mod.get('_sVersion') or '?')


def main():
    today = datetime.date.today()
    if '--mark' in sys.argv:
        eid = sys.argv[sys.argv.index('--mark') + 1]
        path = os.path.join(ROOT, 'entries', eid + '.json')
        entry = json.load(open(path, encoding='utf-8'))
        entry['source']['checked'] = today.isoformat()
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(entry, indent=1, ensure_ascii=False) + '\n')
        print('%s checked %s' % (eid, today))
        return
    due, news, unasked = [], [], []
    for _path, e in entries():
        src = e.get('source') or {}
        if (e.get('metadata') or {}).get('gamebanana'):
            try:
                change = gamebanana_news(e)
            except (OSError, ValueError, KeyError) as error:
                unasked.append((e, str(error)[:120]))
                continue
            if change:
                news.append((e, change))
            # An upstream elsewhere too (Snowy: its author's Drive folder): looked at by hand
            if 'gamebanana.com' in str(src.get('upstream', 'gamebanana.com')):
                continue
        if src.get('type') != 'hosted' or not src.get('upstream'):
            continue
        try:
            last = datetime.date.fromisoformat(src.get('checked') or '2000-01-01')
        except ValueError:
            last = datetime.date(2000, 1, 1)
        if (today - last).days >= DUE_DAYS:
            due.append((e, last))
    if due:
        print('These hosted mods have authors who may have released a newer version since '
              'they were last checked. For each: look at its page; if there is a new version, '
              'publish it (`scripts/publish_hosted.py <id> <zip> - <version> 1`); either way, '
              'mark it checked (`scripts/check_upstream.py --mark <id>`).\n')
        print('| Mod | Ours | Last checked | Page |')
        print('|---|---|---|---|')
        for e, last in due:
            print('| %s (`%s`) | %s-%s | %s | %s |' % (e['name'], e['id'], e.get('version', ''),
                                                      e.get('revision', ''), last, e['source']['upstream']))
        print()
    if news:
        print('These mods from GameBanana have a new file there. For each: a zip is linked '
              'directly - point `download` (url, size, md5) and `metadata.gamebanana.file` at '
              'the new file; a .rar/.7z is repacked and published '
              '(`scripts/publish_hosted.py`).\n')
        print('| Mod | Ours | What changed | Page |')
        print('|---|---|---|---|')
        for e, change in news:
            page = (e.get('source') or {}).get('page') or (e.get('source') or {}).get('upstream', '')
            print('| %s (`%s`) | %s | %s | %s |' % (e['name'], e['id'], e.get('version', ''), change, page))
        print()
    if unasked:
        print('GameBanana could not be asked about these (look by hand):\n')
        for e, error in unasked:
            print('- %s (`%s`): %s' % (e['name'], e['id'], error))


if __name__ == '__main__':
    main()
