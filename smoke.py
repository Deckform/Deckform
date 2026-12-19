"""Offscreen integration test for Anki Desktop 26.11. See README.md."""
import json, os, sys, tempfile, traceback
from pathlib import Path
base=Path(tempfile.mkdtemp(prefix="deck-test-"))
os.environ.update(HOME=str(base),QT_QPA_PLATFORM="offscreen",QTWEBENGINE_CHROMIUM_FLAGS="--disable-gpu --disable-background-networking")
import aqt, anki.lang
from aqt import gui_hooks as hooks, QTimer
anki.lang.set_lang("en_US")
aqt.AnkiApp.secondInstance=lambda self:False
aqt.AnkiQt.setup_auto_update=lambda *a: None
aqt.AnkiQt.maybe_check_for_addon_updates=lambda *a: None
pm=aqt.ProfileManager(base)
print(base,pm.setupMeta())
pm.setLang('en_US')
pm.create("Sandbox")
pm.load("Sandbox")
pm.save()
del pm
from aqt.addons import AddonManager, InstallOk
from aqt.theme import theme_manager, Theme
manifest = json.loads((Path(__file__).parent / "addon/manifest.json").read_text())
package = Path("outputs", manifest["name"].replace(" ", "-")+"-1.3.0.ankiaddon").resolve()
Path("work").mkdir(exist_ok=True)
original=AddonManager.loadAddons
def install(manager):
    if Path(aqt.mw.pm.base).resolve() != base.resolve():
        raise RuntimeError("Anki did not use the isolated base")
    result=manager.install(str(package))
    print("Install",result)
    assert isinstance(result,InstallOk) and result.compatible
    original(manager)
AddonManager.loadAddons=install
def fail(*args):
    traceback.print_exception(*args)
    os._exit(1)
sys.excepthook=fail
def init():
    global mw,col
    sys.excepthook=fail
    mw=aqt.mw
    if Path(mw.pm.base).resolve() != base.resolve():
        raise RuntimeError("Test profile mismatch")
    mw.pm.set_theme(Theme.LIGHT)
    theme_manager.set_night_mode(False)
    theme_manager.apply_style()
    mw.resize(1040,760)
    col=mw.col
    for name,count in [("Arts::Architecture",3),("Arts::Painting",5),("Languages::French",4),("Languages::Italian",6),("Music theory",3),("World history",7)]:
        did=col.decks.id(name)
        for i in range(count):
            note=col.new_note(col.models.current())
            note.fields=[name+" "+str(i),"Sample answer"]
            col.add_note(note,did)
            if i == 1:
                card = note.cards()[0]
                card.type = card.queue = 1
                card.due = 1
                card.left = 1001
                col.update_card(card)
            if i >= 2 and (i % 2 == 0 or count > 5):
                col.sched.set_due_date([note.cards()[0].id],"0")
    mw.moveToState("deckBrowser")
    mw.toolbar.draw()
    QTimer.singleShot(850,step)
def capture(name):
    print(name,mw.state)
    mw.grab().save("work/"+name+".png")
menus=[]
def menu_opened(menu,did):
    menus.append((did,[action.text() for action in menu.actions()]))
    QTimer.singleShot(60,menu.close)
hooks.deck_browser_will_show_options_menu.append(menu_opened)
def flow():
    if "--interactions" in sys.argv:
        from interactions import exercise
        yield from exercise(mw,capture)
        return
    if "--bench" in sys.argv:
        from benchmark import measure
        yield from measure(mw)
        return
    if "--features" in sys.argv:
        from features import exercise
        yield from exercise(mw,capture)
        return
    cycle=(mw.toolbarWeb,'(() => {         const slider = document.querySelector(".dvl-slider");         slider.value = (slider.valueAsNumber+1)%4;         slider.dispatchEvent(new Event("input"));         slider.dispatchEvent(new Event("change"));     })()')
    if "--large" in sys.argv:
        # Verify that deferred groups preserve Anki's row actions and scroll targets.
        for n in range(116):
            col.decks.id(f"Z test deck {n:03}")
        mw.deckBrowser.refresh()
        yield "true"
        for i in range(4):
            yield "window.scrollTo(0,document.body.scrollHeight)"
            result = yield """(() => {
              const rows=document.querySelectorAll("tr.deck");
              const last=rows[rows.length-1], rect=last.getBoundingClientRect();
              return [rows.length,document.querySelectorAll(".dvl-chunk").length,
                      last.querySelector("a.deck").textContent.includes("Z test deck 115"),
                      rect.bottom<=innerHeight+2 && rect.top>=0,
                      document.body.scrollWidth<=innerWidth,
                      last.classList.contains("ui-draggable")];
            })()"""
            print("Large deck tree",i,result)
            assert result == [120,4 if i!=3 else 0,True,True,True,True],result
            yield cycle
        yield 'Array.from(document.querySelectorAll("tr.deck .opts a")).at(-1).click()'
        assert menus and menus[-1][0]==col.decks.id("Z test deck 115")
        print("PASS large")
        return
    fold='document.querySelector("a.collapse").click()'
    state='[["Classic","Studio","Folio Index","Folio"][document.documentElement.dataset.look],document.querySelectorAll("tr.deck").length,document.body.scrollWidth<=innerWidth,Array.from(document.querySelectorAll(".dvl-art")).every(img=>img.naturalWidth>0)]'
    brand_check = """(() => {
      const brand=document.querySelector(".dvl-brand");
      const accent=brand.querySelector(".dvl-wordmark");
      const nav=document.querySelector(".header .toolbar").getBoundingClientRect();
      const picker=document.querySelector(".dvl-picker").getBoundingClientRect();
      return brand.textContent.trim() === "Anki Deckform" &&
        getComputedStyle(accent).color !== getComputedStyle(brand).color &&
        brand.getBoundingClientRect().right < nav.left && nav.right < picker.left &&
        picker.right <= innerWidth;
    })()"""
    assert (yield (mw.toolbarWeb,brand_check))
    yield fold
    yield 'document.querySelectorAll("a.collapse")[1].click()'
    for i,name in enumerate(["Classic","Studio","Folio Index","Folio","Classic"]):
        if i==3:
            yield fold
            yield 'document.querySelectorAll("a.collapse")[1].click()'
        if i:
            yield cycle
        info=yield state
        print(info)
        assert (yield (mw.toolbarWeb,brand_check))
        assert (yield (mw.toolbarWeb, 'document.querySelector(".dvl-picker .dvl-caption").innerText')) == name
        assert (yield (mw.toolbarWeb, 'getComputedStyle(document.querySelector(".dvl-picker")).visibility')) == "visible"
        assert info==[name,8 if i<3 else 4,True,True],info
        if i:
            assert mw.addonManager.getConfig(manifest["package"])["style"]==name
            meta = base / "addons21" / manifest["package"] / "meta.json"
            assert json.loads(meta.read_text())["config"]["style"] == name
        if i<4:
            assert (yield 'document.querySelectorAll("tr.deck.ui-draggable.ui-droppable").length')==info[1]
            capture(name.replace(" ","-"))
        if i==1:
            yield 'document.querySelectorAll("a.deck")[3].click()'
            assert (yield 'document.querySelector(".dvl-name").textContent')=='Languages'
        if i==3:
            yield fold
            assert (yield 'document.querySelector(".dvl-path").textContent')=="Arts"
            yield fold
    yield 'document.querySelector(".opts a").click()'
    print(menus)
    assert menus and menus[-1][0]==col.decks.id("Arts")
    yield 'document.querySelector("a.deck").click()'
    capture("overview")
    assert (yield (mw.toolbarWeb, 'getComputedStyle(document.querySelector(".dvl-picker")).visibility')) == "hidden"
    assert mw.state=="overview"
    yield 'document.querySelector("#study").click()'
    assert mw.state=="review" and mw.reviewer.state=="question"
    assert (yield 'document.documentElement.hasAttribute("data-dvl")') is False
    card=mw.reviewer.card
    before=len(col.get_review_logs(card.id))
    yield (mw.bottomWeb,'document.querySelector("#ansbut").click()')
    assert mw.reviewer.state=="answer"
    capture("answer")
    assert (yield (mw.bottomWeb,'!!document.querySelector("#df-progress")'))
    yield (mw.bottomWeb, """document.querySelector('button[data-ease="3"]').click()""")
    assert len(col.get_review_logs(card.id))==before+1
    print("Native rating recorded",card.id)
    assert sys.modules["deckform"].review_streak(col)==1
    mw.moveToState("deckBrowser")
    yield 'true'
    yield cycle
    yield 'document.querySelectorAll("a.deck")[2].click()'
    assert (yield 'document.querySelector(".dvl-name").textContent') == "Music theory"
    yield 'document.querySelector(".dvl-study").click()' 
    for _ in range(10):
        if mw.state == "review" and mw.reviewer.card:
            break
        yield 'true'
    print("studio study",mw.state,col.decks.selected())
    assert mw.state=="review" and mw.reviewer.card.did==col.decks.id("Music theory")
    from PyQt6.QtTest import QTest
    from aqt.qt import Qt
    # Menu popups can leave an offscreen window inactive.
    mw.activateWindow()
    mw.web.setFocus()
    yield 'true'
    print("Qt active", mw.isActiveWindow(), aqt.QApplication.focusWidget())
    QTest.keyClick(mw.windowHandle(), Qt.Key.Key_Space)
    yield "true"
    print("Space shortcut", mw.reviewer.state)
    assert mw.reviewer.state == "answer"
    QTest.keyClick(mw.windowHandle(), Qt.Key.Key_D)
    yield "true"
    print("Decks shortcut", mw.state)
    assert mw.state == "deckBrowser"
    mw.pm.set_theme(Theme.DARK)
    theme_manager.set_night_mode(True)
    theme_manager.apply_style()
    mw.moveToState("deckBrowser")
    mw.toolbar.draw()
    yield 'true'
    for name in ["Studio","Folio Index","Folio","Classic"]:
        info=yield state
        assert info[0]==name
        capture("Night-"+name.replace(" ","-"))
        print((yield '[document.body.className, getComputedStyle(document.body).backgroundColor]'))
        yield cycle
    for width in [770,620,490,520]:
        mw.resize(width,680)
        yield "true"
        print("Checking toolbar width",mw.width())
        assert (yield (mw.toolbarWeb,brand_check)),width
    capture('narrow')
    assert (yield state)[2]
    # Exercise escaped text, current-deck handling and a deeper branch.
    col.decks.id("Arts::Painting::A <b> & 色 " + "Long " * 16)
    mw.deckBrowser.refresh()
    yield 'true'
    yield fold
    yield 'document.querySelectorAll("a.collapse")[1].click()'
    for i in range(4):
        info=yield state
        assert (yield (mw.toolbarWeb,brand_check))
        assert info[1]==7 and info[2],info
        assert (yield 'document.querySelectorAll("a.deck")[3].textContent.includes("<b> & 色")')
        yield cycle
    assert (yield (mw.toolbarWeb, 'document.body.scrollWidth <= innerWidth'))
    # Test real Chromium range input through the Qt widget as well.
    from aqt.qt import QPoint
    dims = yield (mw.toolbarWeb, """(() => {
      const s=document.querySelector(".dvl-slider"), r=s.getBoundingClientRect();
      return [r.left+6+(r.width-12)/3,r.right-6,r.y+r.height/2];
    })()""")
    x1,x2,y = map(round,dims)
    target = mw.toolbarWeb.focusProxy()
    left = Qt.MouseButton.LeftButton
    before_drag=yield (mw.toolbarWeb,"document.documentElement.dataset.look")
    QTest.mousePress(target, left, pos=QPoint(x1,y))
    QTest.mouseMove(target, QPoint(x1+9,y), 40)
    yield 'true'
    midway=yield (mw.toolbarWeb,'[document.querySelector(".dvl-track b").style.transform,document.documentElement.dataset.look]')
    print("Between stops",midway)
    assert "29px" in midway[0] and midway[1]==before_drag,midway
    QTest.mouseMove(target, QPoint(x2,y), 40)
    QTest.mouseRelease(target, left, pos=QPoint(x2,y))
    yield 'true'
    after_drag = yield state
    print("Pointer drag",after_drag)
    assert after_drag[0] == "Folio"
    mw.toolbarWeb.setFocus()
    yield (mw.toolbarWeb,'document.querySelector(".dvl-slider").focus()')
    for expected in ["Folio Index", "Studio"]:
        QTest.keyClick(mw.windowHandle(), Qt.Key.Key_Left)
        yield 'true'
        info = yield state
        print("Arrow key",info)
        assert info[0] == expected
    print("PASS")
def step(value=None):
    try:
        expr=test.send(value)
    except StopIteration:
        os._exit(0)
    web,js=expr if isinstance(expr,tuple) else (mw.web,expr)
    web.evalWithCallback(js,lambda result:QTimer.singleShot(370,lambda:step(result)))
if "--interactions" in sys.argv:
    from interactions import add_marker
    hooks.deck_browser_will_render_content.append(add_marker)
test=flow()
hooks.profile_did_open.append(lambda:QTimer.singleShot(400,init))
app=aqt._run(["anki","-b",str(base),"-p","Sandbox","-l","en_US"],exec=False)
QTimer.singleShot(140000,lambda:os._exit(3))
app.exec()
