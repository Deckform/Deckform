"""Isolated, warm Qt WebEngine timing. Excludes database, network and paint."""
import json
import statistics
from time import perf_counter_ns
import sys


def measure(mw):
    df = sys.modules["deckform"]
    browser = mw.deckBrowser
    native = browser._renderDeckTree(browser._render_data.tree)
    # Identical table, CSS and scripts in all runs except for the UI being timed.
    # Keep Anki's already loaded base styles, recreate its table for each pass.
    code = """
    (() => {
      const input = %s;
      const dvl = document.querySelector('style[data-test]') ||
        Array.from(document.querySelectorAll('style')).find(s=>s.textContent.includes('--dvl-paper'));
      if (!dvl) return 'No add-on style';
      const box = document.createElement('div');
      box.innerHTML = '<table>'+input+'</table>';
      const sample = box.querySelector('tr.deck').outerHTML;
      const head = box.querySelector('tr:has(th.count)').outerHTML;
      const decorate = () => {%s};
      const dashboard = () => {%s};
      const results = {};
      for (const n of [8,100,500]) {
        const rows=Array.from({length:n},(_,i)=>sample.replace(/id='?["0-9]+'?/, 'id="'+(i+1)+'"')).join('');
        const html='<center><table>'+head+rows+'</table><div id="studiedToday">Studied 12 cards in 3 minutes today</div></center>';
        const samples = [[],[],[]];
        for (let pass=0;pass<13;++pass) {
          for(let variant=0;variant<3;variant++){
            const mode=(pass+variant)%%3;
            document.body.replaceChildren();
            dvl.disabled=mode===0;
            document.body.offsetHeight;
            const start=performance.now();
            document.body.innerHTML=html;
            if (mode!==0) decorate();
            if (mode===2) dashboard();
            document.body.offsetHeight;
            if(pass>1) samples[mode].push(performance.now()-start);
          }
        }
        results[n]=samples;
      }
      return results;
    })()
    """ % (json.dumps(native),df.DECKS,df.DASHBOARD)
    results=yield code
    assert isinstance(results,dict),results
    print("Median milliseconds for native table / themed tree only / tree with default dashboard")
    for n, timings in results.items():
        print(n, [round(statistics.median(group),2) for group in timings])
    print("PASS performance")
