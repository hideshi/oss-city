#!/usr/bin/env python3
"""地図を検証し、ソースの行番号を引き、1枚のHTMLにまとめる。
使い方: build.py <地図のフォルダ> <対象ソースのフォルダ> [-o 出力.html] [--lang en] [--alt 別の言語のページ]
--lang を付けると、<地図のフォルダ>/<言語>/ にある訳文で文章を差し替える。構造は元の地図をそのまま使う。
エラーがあれば終了コード1で止まり、HTMLは作らない。"""
import argparse, glob, json, os, re, sys

ap = argparse.ArgumentParser()
ap.add_argument("map"); ap.add_argument("source"); ap.add_argument("-o", "--out"); ap.add_argument("--view", default="city", choices=["city", "puzzle"])
ap.add_argument("--lang", help="訳文のフォルダ名（例: en）。省くと地図の元の言語"); ap.add_argument("--alt", help="別の言語のページへのリンク先（例: en/git.html）")
a = ap.parse_args()
errors, warns, cache = [], [], {}

def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def lines(rel):
    if rel not in cache:
        root = os.path.realpath(a.source); p = os.path.realpath(os.path.join(root, rel))
        ok = p.startswith(root + os.sep) and os.path.isfile(p)
        cache[rel] = open(p, encoding="utf-8", errors="replace").read().split("\n") if ok else None
    return cache[rel]

DEF = re.compile(r"^\s*(#\s*define|typedef|struct|class|def|func|fn|pub|impl|interface|type|enum|trait|case|static|export|const)\b")
def find(ref):
    """'path', 'path#symbol', 'path#symbol>text' を行番号にする。"""
    path, _, rest = ref.partition("#"); sym, _, text = rest.partition(">")
    src = lines(path)
    if src is None: return None, "ファイルがない"
    if not sym: return 1, None
    if re.fullmatch(r"\w+\.\w+", sym) and find(path + "#" + sym.partition(".")[0])[0]:
        # 「外側.内側」: 外側の定義を見つけ、その後ろで最初に現れる内側の定義を指す
        outer, _, inner = sym.partition(".")
        n, why = find(path + "#" + outer)
        if n is None: return None, why
        d = re.compile(r"\b(fn|func|def|function|struct|class|enum|union|const|type)\s+" + re.escape(inner) + r"(?!\w)")
        hit = next((j for j in range(n, len(src)) if d.search(src[j])), None)
        if hit is None: return None, "外側の定義より後ろに内側の定義がない"
        if text:
            for j in range(hit, len(src)):
                if text in src[j]: return j + 1, None
            return None, "関数より後ろに指定の文がない"
        return hit + 1, None
    word, best = re.compile(r"(?<!\w)" + re.escape(sym) + r"(?!\w)"), None
    for i, l in enumerate(src):
        if not word.search(l): continue
        s = l.strip(); score = 1
        dm = re.match(r"#\s*define\s+(\w+)", s)
        if s.startswith(("*", "/*", "//", "#include")) or (s.startswith("# ") and not dm) or not word.search(re.split(r"/\*|//", l)[0]): score = 0
        elif dm and dm.group(1) != sym: score = 0
        else:
            if not l[:1].isspace(): score += 3
            if DEF.match(l): score += 2
            if re.search(r"\b(struct|class|interface|enum|type)\s+" + re.escape(sym) + r"\s*[:{(<]", l): score += 5
            if re.search(r"\b(fn|func|def|function)\s+" + re.escape(sym) + r"\s*[(<\[]", l): score += 5
            if re.search(r"\bconst\s+" + re.escape(sym) + r"\s*=\s*(extern |packed )?(struct|enum|union)\b", l): score += 5
            # 宣言だけの行（; で終わる）は定義より下げる。複数行の引数は先まで見る
            j = i
            while j < min(i + 25, len(src)) and not re.search(r"[;{]", src[j]): j += 1
            tail = re.search(r"[;{]", src[j]) if j < len(src) else None
            if tail and tail.group() == ";" and not s.startswith("#"): score -= 3
        if best is None or score > best[0]: best = (score, i)
    if best is None: return None, "シンボルが見つからない"
    if best[0] <= 0: warns.append(f"{ref}: 定義らしい行がなく、{best[1]+1}行目の言及を指した")
    i = best[1]
    if text:
        for j in range(i, len(src)):
            if text in src[j]: return j + 1, None
        return None, "関数より後ろに指定の文がない"
    return i + 1, None

index = load(os.path.join(a.map, "index.json"))
if "parent" in index or any(p["id"] == "index" for p in index["pieces"]):
    sys.exit("誤り: 領域のidに index は使えない（index.json と重なる）。別の名前にする")
levels = {"": index["pieces"]}
for p in sorted(glob.glob(os.path.join(a.map, "*.json"))):
    if os.path.basename(p) in ("index.json", "flows.json"): continue
    d = load(p); levels[d["parent"]] = d["pieces"]

byid, parent = {}, {}
for lv, ps in levels.items():
    for p in ps:
        if p["id"] in byid: errors.append(f"{p['id']}: idが重複")
        if not re.fullmatch(r"[a-z0-9]+(\.[a-z0-9]+)*", p["id"]): errors.append(f"{p['id']}: idは英小文字、数字、ピリオドだけ")
        byid[p["id"]] = p; parent[p["id"]] = lv
for lv in levels:
    if lv and lv not in byid: errors.append(f"{lv}: 親のピースがない")

flat = joined = 0
for lv, ps in levels.items():
    name = lv or "全体"; cell = {}; seen = []
    for p in ps:
        for k in ("name", "role", "text", "src", "links"):
            if k not in p or (k != "links" and not p[k]): errors.append(f"{p['id']}: {k} がない")
        for t in list(p.get("links", {})) + p.get("touches", []):
            if t not in byid: errors.append(f"{p['id']}: つながり先 {t} がない")
            if t == p["id"]: errors.append(f"{p['id']}: 自分自身につながっている")
        p["lines"] = []
        for r in p.get("src", []):
            n, why = find(r); p["lines"].append(n)
            if n is None: errors.append(f"{p['id']}: {r} … {why}")
        if p.get("cross"): continue
        x, y, w = (p["at"] + [1])[:3]
        for c in range(x, x + w):
            if (c, y) in cell: errors.append(f"{p['id']}: 場所が {cell[c, y]} と重なる")
            cell[c, y] = p["id"]
        if seen and not any(t in seen for t in p["links"]) and not any(p["id"] in byid[s]["links"] for s in seen):
            errors.append(f"{p['id']}: 先に置いたどのピースにもつながらない（順番か links を見直す）")
        seen.append(p["id"])
    W = max(c for c, _ in cell) + 1; H = max(r for _, r in cell) + 1
    if len(cell) != W * H: errors.append(f"{name}: 盤面に穴が {W*H-len(cell)} か所ある")
    pairs = {frozenset((cell[c, r], cell[n])) for c, r in cell for n in ((c+1, r), (c, r+1)) if n in cell and cell[n] != cell[c, r]}
    for pr in pairs:
        x, y = pr
        if y in byid[x]["links"] or x in byid[y]["links"]: joined += 1
        else: flat += 1
    for p in ps:
        for t in p.get("links", {}):
            if parent.get(t) == lv and not p.get("cross") and frozenset((p["id"], t)) not in pairs:
                warns.append(f"{p['id']} → {t}: 同じ階層でつながるのに隣り合っていない（文章だけで示される）")

FORMS = {"tower", "factory", "silo", "library", "tank", "gate", "station"}
fp = os.path.join(a.map, "flows.json")
flows = load(fp)["flows"] if os.path.exists(fp) else []
if a.view == "city":
    for p in byid.values():
        if p["id"] in levels or p.get("cross"): continue
        if p.get("form") not in FORMS: errors.append(f"{p['id']}: form がないか、知らない形（{p.get('form')}）")
for f in flows:
    for s in f["steps"]:
        if s[0] not in byid: errors.append(f"flows/{f['id']}: 行き先 {s[0]} がない")
        elif s[0] in levels or byid[s[0]].get("cross"): errors.append(f"flows/{f['id']}: {s[0]} は建物ではない")

# ---- 訳文の差し替え。訳すのは文章だけで、id、場所、出典、つながり先は元の地図のまま ----
lang = index.get("lang", "ja")
if a.lang and a.lang != lang:
    lang = a.lang; td = os.path.join(a.map, lang); tr = {}
    def tload(name):
        q = os.path.join(td, name)
        if not os.path.exists(q): errors.append(f"訳文 {lang}/{name} がない"); return {}
        return load(q)
    ti = tload("index.json")
    for k in ("version", "summary"):
        if ti.get(k): index[k] = ti[k]
        else: errors.append(f"訳文 {lang}/index.json: {k} がない")
    for lv in levels: tr.update(tload((lv or "index") + ".json").get("pieces", {}))
    for i in tr:
        if i not in byid: errors.append(f"訳文 {i}: 元の地図にないid")
    for i, p in byid.items():
        t = tr.get(i)
        if not t: errors.append(f"訳文 {i}: ない"); continue
        for k in ("name", "role", "text"):
            if t.get(k): p[k] = t[k]
            else: errors.append(f"訳文 {i}: {k} がない")
        if bool(p.get("without")) != bool(t.get("without")): errors.append(f"訳文 {i}: without の有無が元と違う")
        elif p.get("without"): p["without"] = t["without"]
        if set(t.get("links", {})) != set(p["links"]): errors.append(f"訳文 {i}: links の相手が元と違う")
        else: p["links"] = {k: t["links"][k] for k in p["links"]}
    tf = tload("flows.json").get("flows", {}) if flows else {}
    for f in flows:
        t = tf.get(f["id"])
        if not t or not t.get("name") or len(t.get("steps", [])) != len(f["steps"]) or not all(t["steps"]): errors.append(f"訳文 flows/{f['id']}: ないか、手順の数が元と違う"); continue
        f["name"] = t["name"]
        for s, x in zip(f["steps"], t["steps"]): s[1] = x
    if re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", json.dumps([levels, flows, index["summary"], index["version"]], ensure_ascii=False)) and lang == "en": warns.append("英語の訳文に、かなか漢字が残っている")
TITLE = {"ja": "{}の街", "en": "{} City"}
DESC = {"ja": "{}の内部構造を、3Dの街として見せる解説ページ。領域は街区、部品は建物、つながりは道路になる。見て回る、解説を読みながら1棟ずつ建てる、代表的な操作を荷物の動きで追う、の3通りで使う。",
        "en": "The internals of {} shown as a 3D city. Areas are districts, parts are buildings, and connections are roads. Explore it, build it one building at a time while reading the explanations, or follow a typical operation as a truck drives its route."}
ALT = {"ja": ("English", "en"), "en": ("日本語", "ja")}

def body(ref, n):
    """定義の行から、字下げのない } までの行数。関数の大きさの目安。"""
    if ">" in ref: ref = ref.partition(">")[0]; n = find(ref)[0]
    src = lines(ref.partition("#")[0])
    if "#" not in ref or not src or not n: return 0
    case = re.match(r"\s*case\b", src[n-1])
    # 字下げされた定義（構造体の中のメソッドなど）は、同じ字下げの } までを数える
    ind = re.match(r"[ \t]*", src[n-1]).group()
    if ind and not case and re.search(r"\b(fn|func|def|function|struct|enum|union)\b", src[n-1]):
        if not src[n-1].rstrip().endswith("{"): 
            k = next((j for j in range(n-1, min(n+25, len(src))) if src[j].rstrip().endswith("{")), None)
            if k is None: return 1
        for j in range(n, min(n + 3000, len(src))):
            if src[j].startswith(ind + "}"): return j - n + 2
        return 1
    for j in range(n, min(n + 3000, len(src))):
        if src[j].startswith("}") or case and re.match(r"\s*case\b", src[j]) and j > n + 1: return j - n + 2
        if not case and j < n + 2 and src[j-1].rstrip().endswith(";") and not src[n-1].rstrip().endswith("{"): return 1
    return 1

cov = index.get("coverage")
if cov:
    g = lambda pats: {os.path.relpath(f, a.source) for q in pats for f in glob.glob(os.path.join(a.source, q))}
    files = g(cov["include"]) - g(cov.get("exclude", []))
    used = {r.partition("#")[0] for p in byid.values() for r in p["src"]}
    n = {f: len(lines(f)) for f in files}; miss = sorted(files - used, key=lambda f: -n[f])
    print(f"出典に挙げたファイル: {len(files & used)}/{len(files)}（そのファイルの行数は全体の{100*sum(n[f] for f in files & used)//max(1,sum(n.values()))}%）")
    print("  まだ触れていない大きなファイル: " + ", ".join(f"{f}({n[f]}行)" for f in miss[:8]))
refs = sum(len(p["src"]) for p in byid.values())
print(f"ピース {len(byid)}個 / 階層 {len(levels)}枚 / 出典 {refs}か所 / 隣同士: つながる {joined}、つながらない {flat}")
for w in warns: print("注意:", w)
for e in errors: print("誤り:", e)
if errors: sys.exit(1)
if a.out:
    data = {k: index[k] for k in ("project", "version", "repo", "commit", "summary")}; data["lang"] = lang; data["levels"] = levels; data["flows"] = flows
    if a.alt: data["alt"] = {"href": a.alt, "label": ALT.get(lang, ALT["en"])[0], "lang": ALT.get(lang, ALT["en"])[1]}
    for p in byid.values(): p["size"] = sum(body(r, n) for r, n in zip(p["src"], p["lines"]))
    tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../viewer", a.view + ".html"), encoding="utf-8").read()
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    name = re.sub(r"[<>&\"]", "", index["project"])
    html = tpl.replace("{{LANG}}", lang).replace("{{TITLE}}", TITLE.get(lang, TITLE["en"]).format(name)).replace("{{DESC}}", DESC.get(lang, DESC["en"]).format(name)).replace("{{PROJECT}}", name).replace("{{DATA}}", js)
    open(a.out, "w", encoding="utf-8").write(html); print("書き出し:", a.out, len(html), "文字")
