# vwmcp: put the "vwmcp" command in the current workspace and give it its
# shortcut. Run by Vectorworks' Install Partner Products after it has copied
# the plug-in, and by `vwmcp doctor` to repair a missing shortcut. KEY and
# MODS are filled in by vwmcp.
#
# Every run records what it did in <VWMCP_HOME>/ipc/workspace.json, so
# `vwmcp setup` and `vwmcp doctor` can tell the user when the shortcut could
# not be assigned instead of reporting success.
import json
import os
import time

import vs

TOOLS = '6C98F4E0-9E8E-11DB-B5DD-000F1F82BA93'  # the Tools menu
NAME = 'vwmcp'
KEY = '{{KEY}}'
MODS = {{MODS}}  # 1 = Ctrl, 2 = Shift, 4 = Alt
# Earlier bridge commands that may hold the same shortcut.
OLD_NAMES = ('VW MCP', 'VWX Bridge Start')
# Universal names the Utilities submenu has been seen under.
UTILITIES = ('Utilities',)

status = {'time': time.time(), 'key': KEY, 'mods': MODS, 'steps': [],
          'menu_path': None, 'shortcut_set': False}


def step(msg):
    status['steps'].append(msg)


def children(path):
    try:
        return [vs.ws2GetMenuAt(path, i) for i in range(vs.ws2GetMenusCnt(path))]
    except Exception:
        return []


def walk(path, depth=0):
    for u in children(path):
        p = path + '/' + u if path else u
        yield p, u
        if depth < 4:
            yield from walk(p, depth + 1)


def title_of(path):
    try:
        return vs.ws2GetMenuInfo(path)[0]
    except Exception:
        return None


def is_ours(path, universal):
    names = {str(universal).lower(), str(title_of(path) or '').lower()}
    return NAME in names


def find():
    """Our menu item: under Tools first, then anywhere in the menu bar
    (a fallback install may put it in another menu)."""
    for root in (TOOLS, ''):
        for p, u in walk(root):
            if is_ours(p, u):
                return p
    return None


def save_status():
    home = os.environ.get('VWMCP_HOME') or os.path.join(
        os.environ.get('LOCALAPPDATA', ''), 'vwmcp')
    try:
        status['vectorworks'] = list(vs.GetVersion())
    except Exception:
        pass
    try:
        ipc = os.path.join(home, 'ipc')
        os.makedirs(ipc, exist_ok=True)
        tmp = os.path.join(ipc, 'workspace.json.tmp')
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(status, f)
        os.replace(tmp, os.path.join(ipc, 'workspace.json'))
    except Exception:
        pass


def run():
    tools = children(TOOLS)
    step('Tools menu children: %r' % (tools,))

    # vwmcp's own earlier name: the menu item points at a plug-in that no
    # longer exists, so remove it.
    for p, u in list(walk(TOOLS)):
        if u == 'VW MCP':
            vs.ws2DelMenu(p)
            step('removed stale menu item %s' % p)

    # Free the shortcut from any other command that holds it (vwx-mcp's
    # command, or a built-in one in this language's workspace).
    for p, u in list(walk('')) or list(walk(TOOLS)):
        if is_ours(p, u):
            continue
        try:
            title, has, key, mods = vs.ws2GetMenuInfo(p)
        except Exception:
            continue
        if has and str(key).upper() == KEY and mods == MODS:
            if u in OLD_NAMES:
                vs.ws2SetMenuInfo(p, title, False, '', 0)
                step('freed the shortcut from %s' % p)
            else:
                status['conflict'] = title or u
                step('shortcut also held by %s (%s)' % (title or u, p))

    path = find()
    if path is not None:
        step('found existing menu item %s' % path)
    else:
        sub = next((u for u in tools if u in UTILITIES), None)
        for parent in ([TOOLS + '/' + sub] if sub else []) + [TOOLS]:
            try:
                added = vs.ws2AddMenuItem(parent, NAME, -1)
            except Exception as e:
                added = False
                step('ws2AddMenuItem(%s) raised %r' % (parent, e))
            step('ws2AddMenuItem(%s) -> %r' % (parent, added))
            if added:
                path = find() or parent + '/' + NAME
                break
    if path is None:
        # Fallback: Tools > Third-party, the documented partner location.
        vs.wsEditBegin('vwmcp')
        vs.wsEditAddMenu(NAME)
        vs.wsEditEnd(False)
        step('added through wsEditAddMenu')
        path = find()
        if path is None:
            # The ws2 view may only see the item once changes are committed.
            vs.ws2CommitChanges(False, True)
            path = find()
    status['menu_path'] = path
    if path is None:
        step('menu item not found after adding it; shortcut not set')
    else:
        vs.ws2SetMenuInfo(path, NAME, True, KEY, MODS)
        try:
            _, has, key, mods = vs.ws2GetMenuInfo(path)
            status['shortcut_set'] = bool(has) and str(key).upper() == KEY and mods == MODS
            step('shortcut read back: %r %r %r' % (has, key, mods))
        except Exception as e:
            status['shortcut_set'] = True  # set without error; cannot verify
            step('could not read the shortcut back: %r' % (e,))
    vs.ws2CommitChanges(False, True)


try:
    run()
except Exception as e:  # record, then let Vectorworks report it as usual
    status['error'] = '%s: %s' % (type(e).__name__, e)
    raise
finally:
    save_status()
    # Visible to `vwmcp doctor`, which runs this script as a job.
    globals()['__result__'] = status
