"""Extra checks called by smoke.py --features from an isolated test process."""
import sys
from datetime import datetime
import aqt
from aqt.qt import QTextCursor


def exercise(mw, capture):
    df = sys.modules["deckform"]
    col = mw.col
    assert df.period() == ""
    print("START extras")
    assert (yield 'document.querySelector(".df-count").textContent') == '28 to study'
    yield 'document.querySelector(".df-today").click()'
    print((yield 'document.querySelector(".df-popup").innerText'))
    assert (yield 'document.querySelector(".df-popup").innerText.includes("begin a streak")')
    yield 'document.querySelector("dialog").close()'
    from aqt.qt import Qt
    from PyQt6.QtTest import QTest
    mw.activateWindow()
    mw.web.setFocus()
    yield "true"
    QTest.keyClick(mw.windowHandle(),Qt.Key.Key_F,Qt.KeyboardModifier.ControlModifier)
    yield "true"
    print("Search shortcut", (yield 'document.activeElement.className'))
    assert (yield 'document.activeElement.className') == "df-query"
    QTest.keyClicks(mw.web.focusProxy(),"paint")
    yield "true"
    print("Typed", (yield 'document.querySelector(".df-query").value'))
    names = yield 'Array.from(document.querySelectorAll(".df-results button"),b=>b.textContent)'
    print("Collapsed hits", names)
    capture("Find")
    assert names==["Arts::Painting"]
    yield 'document.querySelector("dialog").close(); window.deckformOpen("launch")'
    capture("Launchpad")
    yield 'document.querySelector(".df-grid button").click()'
    assert df.pomodoro.window.isVisible()
    df.pomodoro.primary.click()
    assert df.pomodoro.timer.isActive()
    yield 'true'
    assert (yield (mw.toolbarWeb,'document.querySelector("#df-timer").hidden')) is False
    df.pomodoro.primary.click()
    assert not df.pomodoro.timer.isActive()
    df.pomodoro.primary.click()
    df.pomodoro.complete()
    assert df.pomodoro.phase=="Break" and df.pomodoro.seconds()==300
    df.pomodoro.reset()
    df.pomodoro.window.close()
    print("Timer start / pause / resume / break / reset OK")
    yield 'document.querySelector("dialog").close(); window.deckformOpen("tour")'
    yield 'document.querySelector(".df-primary").click()'
    assert (yield 'document.querySelector(".df-title").textContent')=="Find and study"
    yield 'document.querySelector("dialog").close(); window.deckformOpen("customize")'
    assert (yield 'getComputedStyle(document.querySelector(".df-places")).display==="grid" && document.querySelector(".df-settings").scrollWidth<=document.querySelector(".df-settings").clientWidth')
    capture("Customize")
    # Place Pomodoro in both locations. Check that AMBOSS can be turned on and off.
    assert df.validated({"dashboard":["timer","timer"],"launchpad":["timer"]})["dashboard"]==["timer"]
    assert df.validated({"header":"invalid"})["header"]=="Split"
    assert "amboss" not in df.prefs["launchpad"]
    assert (yield 'document.querySelectorAll(".df-tool-label svg").length')==8
    yield """(() => {
      const select=id=>document.querySelector('[data-tool="'+id+'"] [data-place="dashboard"]').click();
      select("timer");select("clock");select("greeting");
      document.querySelector('[data-tool="amboss"] [data-place="launchpad"]').click();
      document.querySelector(".df-tabs button:nth-child(2)").click();
      const input=document.querySelector('[data-setting="name"]');
      input.value='Jamie';input.dispatchEvent(new Event('input'));
    })()"""
    capture("Layout")
    yield 'document.querySelector(".df-tabs button:nth-child(3)").click()'
    capture("Study")
    yield """(() => {
      document.querySelector('[data-setting="feedback"]').click();
      document.querySelector(".df-tabs button:last-child").click();
      document.querySelector('[data-setting="schedule"]').click();
      document.querySelector(".df-primary").click();
    })()"""
    print("Layout",df.prefs)
    assert set(df.prefs["dashboard"])=={"summary","search","clock","greeting","timer"}
    assert "timer" in df.prefs["launchpad"] and "amboss" in df.prefs["launchpad"]
    assert df.prefs["feedback"] and df.prefs["schedule"]
    assert df.period(datetime(2026,8,1,12))=="light" and df.period(datetime(2026,8,1,21))=="dark"
    assert (yield 'document.querySelector(".df-greet").textContent.includes("Jamie") && document.querySelectorAll(".df-clock .df-digit").length===12')
    capture("Widgets")
    print("Dual placement, greeting, clock, preferences, schedule OK")
    yield 'window.deckformOpen("customize")'
    capture("Both")
    yield """(() => {
      document.querySelector('[data-tool="amboss"] [data-place="launchpad"]').click();
      const drag = document.querySelector('[data-tool="notes"]');
      const drop = document.querySelector('[data-tool="timer"]');
      const dataTransfer=new DataTransfer();
      for (const [node,type] of [[drag,'dragstart'],[drop,'dragover'],[drop,'drop']])
        node.dispatchEvent(new DragEvent(type,{dataTransfer,bubbles:true,cancelable:true}));
      document.querySelector(".df-tabs button:nth-child(2)").click();
      document.querySelector('[data-setting="showLaunchpad"]').click();
      document.querySelector(".df-primary").click();
    })()"""
    yield "true"
    assert df.prefs["launchpad"]==["notes","timer","guide"] and not df.prefs["showLaunchpad"]
    assert mw.addonManager.getConfig("deckform")["launchpad"]==df.prefs["launchpad"]
    assert (yield 'document.querySelector(".df-widgets button").textContent')=="Pomodoro"
    mw.activateWindow()
    mw.web.setFocus()
    yield "true"
    print("Active",mw.isActiveWindow(),df.launch_key.isEnabled())
    df.launch_key.activated.connect(lambda:print("Launchpad shortcut activated"))
    df.launch_key.activatedAmbiguously.connect(lambda:print("Shortcut conflict"))
    for opened in [True,False]:
        QTest.keyClick(mw.windowHandle(),Qt.Key.Key_L,Qt.KeyboardModifier.ControlModifier|Qt.KeyboardModifier.ShiftModifier)
        yield "true"
        assert (yield 'document.querySelector(".df-popup").open')==opened
        if opened:
            assert (yield 'Array.from(document.querySelectorAll(".df-grid button"),e=>e.textContent)')==["Deck notes","Pomodoro","Quick tour"]
    print("Launchpad shortcut, AMBOSS removal and reorder OK")
    df.save(dict(df.prefs, showLaunchpad=True,schedule=False))
    yield "true"
    for header in ["Inline","Centered","Split"]:
        yield 'window.deckformOpen("customize");document.querySelector(".df-tabs button:nth-child(2)").click()'
        yield f"""document.querySelector('[data-layout="{header}"]').click(); document.querySelector(".df-primary").click()"""
        yield "true"
        assert df.prefs["header"]==header
        assert (yield 'document.querySelector(".df-clock").offsetWidth===76 && getComputedStyle(document.querySelector(".df-digit")).position==="absolute"')
        capture(header)
        mw.resize(490,620)
        yield "true"
        assert (yield 'document.body.scrollWidth<=innerWidth && document.querySelector(".df-actions").getBoundingClientRect().right<=innerWidth')
        capture("Small-"+header)
        mw.resize(1040,760)
        yield "true"
    print("Three header options OK")
    yield 'window.deckformOpen("launch")'
    yield 'document.querySelector(".df-grid button:first-child").click()'
    note=df.notebook
    assert note and note.isVisible()
    note.deck.setCurrentIndex(note.deck.findText("Music theory"))
    note.editor.setPlainText("A < B & C")
    note.deck.setCurrentIndex(note.deck.findText("World history"))
    assert note.editor.toPlainText()==""
    note.deck.setCurrentIndex(note.deck.findText("Music theory"))
    assert note.editor.toPlainText()=="A < B & C"
    note.editor.selectAll()
    assert note.create.isEnabled()
    count=col.note_count()
    note.create.click()
    yield 'true'
    add=aqt.dialogs.getInstance("AddCards")
    if add:
        print("Draft",add.editor.note.fields,add.deck_chooser.selected_deck_id)
        assert add.editor.note.fields[0]=="A &lt; B &amp; C"
        assert add.deck_chooser.selected_deck_id==col.decks.id("Music theory")
    else:
        assert aqt.dialogs.getInstance("NewAddCards")
    assert col.note_count()==count
    print("Notebook switch + draft OK, collection unchanged")
    note.close()
    browser=aqt.dialogs.open("Browser",mw)
    yield 'true'
    assert browser.form.tableView.showGrid() is False
    assert "#235fce" in browser.form.searchEdit.styleSheet()
    df.save(dict(df.prefs,style="Studio"))
    yield 'true'
    assert "#006956" in browser.form.searchEdit.styleSheet()
    browser.grab().save("work/Browse.png")
    print("Browse restyle OK")
    # Never invoke sync or a remote service during the test.
    df.sync_state(True)
    yield 'true'
    assert (yield (mw.toolbarWeb,'document.querySelector("#df-sync").hidden')) is False
    df.sync_state(False)
    assert not df.syncing
    print("Sync UI simulation OK")
    print("PASS features")
