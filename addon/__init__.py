"""Deckform 1.3.0 • SPDX-License-Identifier: AGPL-3.0-or-later.

Deckform is free software distributed without warranty. See LICENSE.
"""
import colorsys
import json
import re
from datetime import datetime, timedelta
from pathlib import Path

from aqt import dialogs, gui_hooks, mw
from aqt.deckbrowser import DeckBrowser, DeckBrowserBottomBar
from aqt.operations import QueryOp
from aqt.operations.deck import set_current_deck
from aqt.overview import Overview, OverviewBottomBar
from aqt.qt import QTimer, QShortcut, QKeySequence
from aqt.reviewer import ReviewerBottomBar
from aqt.theme import theme_manager
from aqt.toolbar import TopToolbar
from aqt.utils import openLink, tooltip
from .tools import Notebook, Pomodoro, browse_style

STYLES = ("Classic", "Studio", "Folio Index", "Folio")
WIDGETS = {"summary","search","clock","greeting","guide","timer","notes","amboss"}
ROOT = Path(__file__).parent
PACKAGE = mw.addonManager.addonFromModule(__name__)
mw.addonManager.setWebExports(__name__, r"art/(?:[0-9]|1[0-9])\.svg")


def source(name):
    return (ROOT / name).read_text(encoding="utf-8")


# Cache packaged files once. Keep the deck CSS and scripts out of the reviewer.
CSS = source("theme.css")
DECK_CSS = CSS + source("decks.css") + source("dashboard.css")
DECKS = source("decks.js").replace("@ART@", f"/_addons/{PACKAGE}/art")
DASHBOARD = source("dashboard.js")
TOOLBAR = source("toolbar.js")
DEFAULTS = json.loads(source("config.json"))


def validated(raw):
    out = DEFAULTS.copy()
    if not isinstance(raw, dict):
        return out
    for key, default in DEFAULTS.items():
        if type(raw.get(key)) is type(default):
            out[key] = raw[key]
    if out["style"] not in STYLES:
        out["style"] = STYLES[0]
    out["hue"] = max(-1, min(359, out["hue"]))
    out["positions"] = {k:v for k,v in out["positions"].items()
                        if k in WIDGETS and v in ("left","center","right")}
    if out["header"] not in ("Split", "Inline", "Centered"):
        out["header"] = DEFAULTS["header"]
    for key in ("dashboard","launchpad"):
        seen = set()
        values = []
        for item in out[key]:
            if isinstance(item, str) and item in WIDGETS and item not in seen:
                seen.add(item)
                values.append(item)
        out[key] = values
    for key in ("dark","light"):
        if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]",out[key]):
            out[key] = DEFAULTS[key]
    out["focus"] = min(120, max(1, out["focus"]))
    out["rest"] = min(60, max(1, out["rest"]))
    out["name"] = out["name"].strip()[:32]
    return out


prefs = validated(mw.addonManager.getConfig(__name__))
notebook = None
intro_pending = True
syncing = media = False
schedule = QTimer(mw)
schedule.setSingleShot(True)


def style_index():
    return STYLES.index(prefs["style"])


def period(now=None):
    if not prefs["schedule"] or prefs["light"] == prefs["dark"]:
        return ""
    time = (now or datetime.now()).strftime("%H:%M")
    a, b = prefs["light"], prefs["dark"]
    light = a <= time < b if a < b else (time >= a or time < b)
    return "light" if light else "dark"


def custom_accent(night):
    # The browser and webviews use the same HSL colors.
    hue = prefs["hue"] / 360
    rgb = colorsys.hls_to_rgb(hue, .76 if night else .29, .64)
    return "#" + "".join(f"{round(c*255):02x}" for c in rgb)


def palette():
    night = (period() == "dark") if period() else theme_manager.night_mode
    day, dark = [
        ("#f6f8fb #ffffff #202634 #235fce #e9f1fe #dce2eb", "#17191f #20232b #eef1f8 #a2c4ff #253550 #393e4c"),
        ("#f2f5f5 #ffffff #162925 #006956 #dceee8 #dbe5e1", "#191f20 #20292a #effaf7 #84dfc2 #26433e #393e4c"),
        ("#f9f6ef #fffcf5 #382d24 #924722 #f1e9db #dfd8c8", "#201f1e #272523 #f7efe3 #e7b87e #332f2b #463e34"),
    ][min(style_index(), 2)]
    result = (dark if night else day).split()
    if prefs["hue"] >= 0:
        result[3] = custom_accent(night)
        result[4] = "#" + "".join(f"{round(int(result[3][i:i+2],16)*.14 + int(result[1][i:i+2],16)*.86):02x}"
                                  for i in (1,3,5))
    return result


def browser_theme(browser):
    browse_style(browser, palette(), prefs["browse"], style_index() >= 2)


def update_colors():
    schedule.stop()
    if not getattr(mw, "col", None):
        return
    value = period()
    if value:
        now = datetime.now()
        minutes = now.hour * 60 + now.minute
        boundaries = [int(t[:2])*60 + int(t[-2:]) for t in (prefs["dark"],prefs["light"])]
        delta = min((t-minutes) % 1440 or 1440 for t in boundaries)
        schedule.start((delta*60 - now.second)*1000 + 100)
    js = (f'if(document.documentElement.dataset.dvl){{const r=document.documentElement;'
          f'r.dataset.period="{value}";r.dataset.look="{style_index()}";'
          f'r.style.setProperty("--hue","{prefs["hue"]}");'
          f'r.toggleAttribute("data-color",{str(prefs["hue"]>=0).lower()});'
          f'window.deckformSyncPicker?.();}}')
    mw.toolbarWeb.eval(js)
    mw.bottomWeb.eval(js)
    if mw.state in ("overview","deckBrowser"):
        mw.web.eval(js)
    browser = dialogs.getInstance("Browser")
    if browser is not None:
        browser_theme(browser)
    if notebook is not None or pomodoro.window:
        from .tools import tool_style
        for dialog in (notebook, pomodoro.window):
            if dialog is not None:
                dialog.setStyleSheet(tool_style(palette()))


def notify(message):
    if prefs["notices"] and getattr(mw, "col", None):
        tooltip(message, period=1800, parent=mw)


def status_code():
    args = [prefs["sync"] and (syncing or media), pomodoro.phase, pomodoro.seconds(),
            pomodoro.timer.isActive()]
    return "window.dfStatus?.(..." + json.dumps(args) + ");"


def status():
    if getattr(mw,"toolbarWeb",None):
        mw.toolbarWeb.eval(status_code())


pomodoro = Pomodoro(lambda: prefs, status, notify, palette)


def sync_state(active):
    global syncing
    was_active = syncing
    syncing = active
    if prefs["sync"]:
        status()
        if was_active and not active:
            notify("Collection sync finished")


def media_state(active):
    global media
    media = active
    if prefs["sync"]:
        status()


def visible(widget):
    return widget in prefs["dashboard"] or widget in prefs["launchpad"]


def open_notes(did):
    global notebook
    if notebook is not None:
        idx = notebook.deck.findData(str(did))
        if idx >= 0:
            notebook.deck.setCurrentIndex(idx)
        notebook.raise_()
        notebook.activateWindow()
        return
    notebook = Notebook(did or mw.col.decks.selected(), palette(), prefs["drafts"])
    notebook.finished.connect(forget_notes)
    notebook.show()


def forget_notes(*args):
    global notebook
    notebook = None


def close_profile():
    global syncing, media
    schedule.stop()
    syncing = media = False
    if notebook is not None:
        notebook.close()
    pomodoro.reset()
    if pomodoro.window is not None:
        pomodoro.window.close()


def decorate(content, context):
    global intro_pending
    # Scope scripts to the Home and toolbar webviews. Never inject into cards.
    script = ""
    if isinstance(context, DeckBrowser):
        page = "decks"
        options = json.dumps(prefs).replace("<", "\\u003c")
        script = DECKS + "\nwindow.deckformPreferences=" + options + ";\n" + DASHBOARD
    elif isinstance(context, TopToolbar):
        page, script = "nav", TOOLBAR + "\n" + status_code()
    elif isinstance(context, Overview):
        page = "overview"
    elif isinstance(context, (DeckBrowserBottomBar, OverviewBottomBar, ReviewerBottomBar)):
        page = "bottom"
    else:
        return
    config = (
        f'document.documentElement.dataset.dvl="{page}";'
        f'document.documentElement.dataset.look="{style_index()}";'
        f'document.documentElement.dataset.period="{period()}";'
    )
    if prefs["hue"] >= 0:
        config += (f'document.documentElement.dataset.color="";'
                   f'document.documentElement.style.setProperty("--hue","{prefs["hue"]}");')
    if page == "decks" and not prefs["ambossWidget"]:
        config += 'document.documentElement.dataset.hideQbank="";'
    if page == "nav":
        if mw.state == "deckBrowser":
            config += 'document.documentElement.dataset.dvlDecks="1";'
        if intro_pending and prefs["intro"]:
            config += 'document.documentElement.dataset.intro="1";'
        intro_pending = False
    elif page == "decks" and prefs["ambient"]:
        config += 'document.documentElement.dataset.ambient="1";'
    css = DECK_CSS if page == "decks" else CSS
    content.head += f"<style>{css}</style><script>{config}</script>"
    if script:
        content.body += f"<script>{script}</script>"


def show_picker(new_state, old_state):
    enable_shortcuts(new_state)
    visible_js = "true" if new_state == "deckBrowser" else "false"
    mw.toolbarWeb.eval(
        f'document.documentElement.toggleAttribute("data-dvl-decks", {visible_js});'
    )


def save(data):
    global prefs
    prefs = validated(data)
    mw.addonManager.writeConfig(__name__, prefs)
    enable_shortcuts(mw.state)
    if not visible("timer"):
        pomodoro.reset()
        if pomodoro.window:
            pomodoro.window.close()
    if notebook is not None and (not visible("notes") or prefs["drafts"] != hasattr(notebook,"create")):
        notebook.close()
    update_colors()
    status()
    mw.deckBrowser.refresh()


def deck_index(context):
    # On-demand traversal also includes descendants hidden under folded parents.
    tree = getattr(getattr(context, "_render_data", None), "tree", None)
    if tree is None:
        return [[str(d.id), d.name] for d in mw.col.decks.all_names_and_ids()]
    result = []
    def visit(parent, prefix):
        for node in parent.children:
            name = prefix + node.name
            result.append([str(node.deck_id), name])
            visit(node, name + "::")
    visit(tree, "")
    return result


def review_streak(col):
    # Only on explicit request. Each probe can stop at the first graded review
    # in an indexed timestamp interval, without loading the full review history.
    end = datetime.fromtimestamp(col.sched.day_cutoff)
    days = 0
    today = True
    while True:
        start = end - timedelta(days=1)
        found = col.db.scalar(
            "select 1 from revlog where id >= ? and id < ? and ease > 0 limit 1",
            int(start.timestamp()*1000), int(end.timestamp()*1000),
        )
        if found:
            days += 1
        elif not today:
            return days
        end, today = start, False


def request_streak():
    collection = mw.col

    def deliver(number):
        if mw.state == "deckBrowser" and mw.col is collection:
            mw.web.eval("window.dfStreak?.(" + json.dumps(number) + ")")

    QueryOp(parent=mw, op=review_streak, success=deliver).failure(
        lambda exc: deliver(None)
    ).run_in_background()


def handle(handled, message, context):
    if handled[0] or not message.startswith(("dvl:", "df:")):
        return handled
    if isinstance(context, TopToolbar) and context.toolbar is mw.toolbar:
        if message == "df:timer" and pomodoro.phase:
            pomodoro.open()
            return True, None
        if message == "df:wheel" and mw.state == "deckBrowser":
            mw.web.eval('window.deckformOpen?.("wheel")')
            return True, None
        choice = re.fullmatch(r"dvl:theme:([0-3])", message)
        if choice and mw.state == "deckBrowser":
            save(dict(prefs,style=STYLES[int(choice[1])]))
            return True, None
        return handled
    if (mw.state != "deckBrowser" or not isinstance(context, DeckBrowser)
            or context is not mw.deckBrowser):
        return handled
    wheel = re.fullmatch(r"df:wheel:([0-3]):(-1|[0-9]{1,3})", message)
    if wheel and int(wheel[2]) < 360:
        save(dict(prefs, style=STYLES[int(wheel[1])], hue=int(wheel[2])))
        return True, None
    if message == "df:streak" and visible("summary"):
        request_streak()
        return True, None
    if message == "df:index":
        return True, deck_index(context)
    if message.startswith("df:save:") and len(message) < 4096:
        try:
            data = json.loads(message[8:])
        except (ValueError, RecursionError):
            return True, None
        if isinstance(data, dict):
            data["style"] = prefs["style"]
            save(data)
        return True, None
    if message == "df:timer" and visible("timer"):
        pomodoro.open()
        return True, None
    if message == "df:amboss" and visible("amboss"):
        openLink("https://next.amboss.com/us/qbank")
        return True, None
    note = re.fullmatch(r"df:notes:([0-9]{1,19})", message)
    if note and visible("notes"):
        open_notes(int(note[1]))
        return True, None
    match = re.fullmatch(r"dvl:study:([0-9]{1,19})", message)
    if match and style_index() == 1:
        did = int(match[1])
        col = mw.col
        if not 0 < did < 2**63 or not col.decks.get(did, default=False):
            return True, None

        def start(_changes):
            if mw.state == "deckBrowser" and mw.col is col and col.decks.selected() == did:
                col.startTimebox()
                mw.moveToState("review")

        set_current_deck(parent=mw, deck_id=did).success(start).run_in_background(
            initiator=context
        )
        return True, None
    return handled


def on_question(_card):
    if not prefs["progress"] or mw.state != "review":
        return
    # Use Anki's already queued counts. No scheduler calls or database reads.
    reviewer = mw.reviewer
    queued = getattr(reviewer, "_v3", None)
    if not queued or not hasattr(queued, "counts"):
        return
    done = len(getattr(reviewer, "_answeredIds", []))
    remaining = sum(queued.counts()[1])
    percent = 100 * done / max(done + remaining, 1)
    mw.bottomWeb.eval("""
    (() => {
      let bar=document.querySelector('#df-progress');
      if (!bar) {
        bar=document.createElement('div');
        bar.id='df-progress';
        bar.append(document.createElement('i'));
        document.body.append(bar);
      }
      bar.firstChild.style.width='%f%%';
      bar.title='%d answered · %d remaining';
    })()
    """ % (percent, done, remaining))


def on_answer(_reviewer, _card, ease):
    if not prefs["feedback"] or ease not in (1,2,3,4):
        return
    color = ("--learn","--quiet","--due","--new")[ease-1]
    mw.bottomWeb.eval("""
    (() => {
      const mark=document.createElement('div');
      mark.id='df-mark';
      mark.style.background='var(%s)';
      document.body.append(mark);
      setTimeout(()=>mark.remove(),220);
    })()
    """ % color)


def shortcut(key, action):
    binding = QShortcut(QKeySequence(key), mw)
    binding.setEnabled(False)
    binding.setAutoRepeat(False)
    binding.activated.connect(lambda: mw.web.eval(f'window.deckformOpen?.("{action}")'))
    return binding


find_key = shortcut("Ctrl+F", "search")
launch_key = shortcut("Ctrl+Shift+L", "launch")


def enable_shortcuts(state):
    find_key.setEnabled(state == "deckBrowser" and visible("search"))
    launch_key.setEnabled(state == "deckBrowser")


schedule.timeout.connect(update_colors)
gui_hooks.webview_will_set_content.append(decorate)
gui_hooks.webview_did_receive_js_message.append(handle)
gui_hooks.state_did_change.append(show_picker)
gui_hooks.browser_will_show.append(browser_theme)
gui_hooks.profile_did_open.append(update_colors)
gui_hooks.profile_will_close.append(close_profile)
gui_hooks.theme_did_change.append(update_colors)
gui_hooks.reviewer_did_show_question.append(on_question)
gui_hooks.reviewer_did_answer_card.append(on_answer)
gui_hooks.sync_will_start.append(lambda: sync_state(True))
gui_hooks.sync_did_finish.append(lambda: sync_state(False))
gui_hooks.media_sync_did_start_or_stop.append(media_state)
