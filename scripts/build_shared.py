"""Збирає спільну версію борду: index.html + приватні дані -> dist/index.html.
Приватні дані лежать у private/ (не комітяться): board_state.json, norms.json."""
import json, datetime, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT/'index.html').read_text(encoding='utf-8')
state = json.loads((ROOT/'private'/'board_state.json').read_text(encoding='utf-8'))
data = {"rev": int(datetime.datetime.now().timestamp()*1000), "savedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(), "state": state}
js = json.dumps(data, ensure_ascii=False, separators=(',',':')).replace('<','\\u003c')
tag = '<script type="application/json" id="boardData">null</script>'
assert src.count(tag)==1, "у index.html має бути порожній boardData (null)"
out = src.replace(tag, '<script type="application/json" id="boardData">'+js+'</script>')
nj = (ROOT/'private'/'norms.json').read_text(encoding='utf-8').strip().replace('<','\\u003c')
ntag = '<script type="application/json" id="boardNorms">null</script>'
assert out.count(ntag)==1
out = out.replace(ntag, '<script type="application/json" id="boardNorms">'+nj+'</script>')
(ROOT/'dist').mkdir(exist_ok=True)
(ROOT/'dist'/'index.html').write_text(out, encoding='utf-8')
print(len(out), 'bytes -> dist/index.html')
