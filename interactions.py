"""Offscreen 1.3 checks. Extra synthetic decks and an inert local Qbank marker only."""
import sys
import aqt
from aqt.qt import Qt, QPoint
from PyQt6.QtTest import QTest


def add_marker(_browser, content):
    content.stats += '<amboss-component-wrapper id="amboss-qbank-widget" style="display:block;height:30px"></amboss-component-wrapper>'


def exercise(mw,capture):
    df=sys.modules["deckform"]
    col=mw.col
    marker='document.querySelector("#amboss-qbank-widget").getBoundingClientRect().height'
    assert (yield marker)==0
    yield 'window.deckformOpen("customize"); document.querySelector(".df-tabs button:last-child").click()'
    capture("Appearance")
    yield 'document.querySelector("[data-setting=ambossWidget]").click();document.querySelector(".df-primary").click()'
    yield 'true'
    print("Widget",df.prefs["ambossWidget"],(yield marker))
    assert (yield marker)==30
    assert "amboss" not in df.prefs["dashboard"]
    df.save(dict(df.prefs,ambossWidget=False,dashboard=["timer","notes","amboss","search","summary","greeting","clock"],name="Jamie"))
    yield 'true'
    assert (yield marker)==0
    print("External widget visibility independent of shortcut OK")
    for tool,key in [("amboss","hide"),("timer","center"),("notes","launchpad")]:
        yield f"""(() => {{
            window.transfer=new DataTransfer();
            const node=document.querySelector('[data-home="{tool}"]');
            node.dispatchEvent(new DragEvent('dragstart',{{dataTransfer:transfer,bubbles:true,cancelable:true}}));
            document.querySelector('.df-drop[data-side="{key}"]').dispatchEvent(new DragEvent('dragover',{{dataTransfer:transfer,bubbles:true,cancelable:true}}));
        }})()"""
        if tool=="timer":capture("Arrange")
        yield f"""document.querySelector('.df-drop[data-side="{key}"]').dispatchEvent(new DragEvent('drop',{{dataTransfer:transfer,bubbles:true,cancelable:true}}))"""
        yield "true"
    assert df.prefs["positions"]=={"timer":"center"}
    assert "amboss" not in df.prefs["dashboard"] and "notes" not in df.prefs["dashboard"]
    assert df.prefs["launchpad"].count("notes")==1
    assert (yield '!!document.querySelector(".df-bucket[data-side=center] [data-home=timer]")')
    print("Home drag, hide and move OK")
    yield 'window.deckformOpen("customize");document.querySelector(".df-tabs button:nth-child(2)").click();document.querySelector("[data-layout=Split]").click();document.querySelector(".df-primary").click()'
    yield "true"
    assert df.prefs["positions"]=={}
    df.save(dict(df.prefs,dashboard=["summary","search"]))
    yield "true"
    browser=aqt.dialogs.open("Browser",mw)
    browser.resize(1120,780)
    browser.search_for("deck:Arts")
    yield "true"
    assert browser.form.tableView.model().rowCount()==8
    yield 'true'
    browser.form.splitter.setOrientation(Qt.Orientation.Vertical)
    browser.form.splitter.setSizes([345,390])
    browser.form.tableView.setColumnWidth(0,215)
    before_fields=browser.editor.note.fields.copy()
    originals=browser._df_base
    print("Browse controls",len(originals[0]))
    mw.activateWindow()
    mw.web.setFocus()
    yield (mw.toolbarWeb,'document.querySelector(".df-wheel-open").click()')
    assert (yield 'document.querySelector(".df-popup").dataset.view')=="wheel"
    coords=yield """(() => {const r=document.querySelector(".df-dial").getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2,r.width/2]})()"""
    print("Dial",coords)
    x,y,r=coords
    target=mw.web.focusProxy()
    left=Qt.MouseButton.LeftButton
    def point(frac):
        return QPoint(round(x-frac*r),round(y))
    QTest.mousePress(target,left,pos=point(.88))
    for pos,label in zip((.9,.64,.4,.14),df.STYLES):
        QTest.mouseMove(target,point(pos),25)
        yield "true"
        actual=yield 'document.querySelector(".df-theme-names [aria-pressed=true]").textContent'
        print("Dial ring",actual)
        assert actual==label
    QTest.mouseMove(target,point(.4),25)
    QTest.mouseRelease(target,left,pos=point(.4))
    yield "true"
    capture("Wheel")
    yield 'document.querySelector(".df-primary").click()'
    yield 'true'
    print("Palette",df.prefs["hue"],df.prefs["style"],df.palette())
    assert abs(df.prefs["hue"]-270)<3 and df.prefs["style"]=="Folio Index"
    assert (yield (mw.toolbarWeb,'document.querySelector(".dvl-caption").textContent'))=="Folio Index"
    assert df.palette()[3] in browser.form.searchEdit.styleSheet()
    assert "Georgia" in browser.sidebarTree.styleSheet()
    assert browser._switch._left_color["light"]==df.palette()[3]
    assert (yield (browser.editor.web,'document.getElementById("df-browse-ui").textContent.includes("#4a1b79")'))
    assert browser.editor.note.fields==before_fields
    browser.grab().save("work/Browse-Folio.png")
    df.save(dict(df.prefs,browse=False))
    yield "true"
    assert (yield (browser.editor.web,'!document.getElementById("df-browse-ui")'))
    assert all(w.styleSheet()==style for w,style in originals[0])
    assert browser._switch._left_color==originals[3][0]
    df.save(dict(df.prefs,browse=True,style="Studio",hue=-1))
    yield "true"
    browser.grab().save("work/Browse-Studio.png")
    assert "#006956" in browser.form.searchEdit.styleSheet()
    print("Live Browse color, font and restore OK")
    for name in ("Cardiology","Neuroscience","Pharmacology","Respiratory","Medicine::Unit 4","Medicine::Cardiology","Biology","Chemistry","Law","Physics","Psychology","Literature","Computer science","Mathematics","Geography"):
        col.decks.id(name)
    df.save(dict(df.prefs,style="Folio"))
    yield "true"
    yield 'Array.from(document.querySelectorAll("a.deck")).find(n=>n.title==="Medicine").closest("tr").querySelector("a.collapse").click()'
    yield 'true'
    arts=yield 'Object.fromEntries(Array.from(document.querySelectorAll("a.deck"),a=>[a.title,a.querySelector("img").getAttribute("src").split("/").pop()]))'
    print(arts)
    for key,n in [("Music theory",3),("Medicine › Unit 4",6),("Cardiology",7),("Medicine › Cardiology",7),("Neuroscience",8),("Computer science",13),("World history",5)]:
        assert arts[key]==str(n)+".svg"
    yield """(() => {
      const a=Array.from(document.querySelectorAll("a.deck")).find(n=>n.title==="Cardiology");
      a.scrollIntoView({block:"center"});
    })()"""
    yield "true"
    assert (yield 'Array.from(document.querySelectorAll("img.dvl-art")).every(i=>i.naturalWidth>0)')
    capture("Subjects")
    print("Motion", (yield 'matchMedia("(prefers-reduced-motion:reduce)").matches'))
    rect=yield '(() => {const r=document.querySelector(".dvl-cover").getBoundingClientRect();return [Math.round(r.left+r.width/2),Math.round(r.top+r.height/2)]})()'
    QTest.mouseMove(mw.web.focusProxy(),QPoint(*rect),30)
    yield 'true'
    state=yield '(()=>{const cover=document.querySelector(".dvl-cover");return [cover.matches(":hover"),getComputedStyle(cover).transform,getComputedStyle(cover).transitionDuration]})()'
    print("Hover",state)
    if not (yield 'matchMedia("(prefers-reduced-motion:reduce)").matches'):
        assert state[0] and "-0.017452" in state[1] and "-5)" in state[1] and state[2]=="0.26s"
    yield 'window.scrollTo(0,document.body.scrollHeight)'
    yield 'true'
    capture("Medical")
    print("PASS interactions")
