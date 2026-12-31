#!/usr/bin/env python3
"""把 source/<分类>/<名称>.txt 生成为 rules/<分类>/<名称>.{yaml,list,json}，
并把同一分类下的所有文件合并成 rules/<分类>/all.{yaml,list,json}。

源文件每行一条：
  example.com          域名及其所有子域（DOMAIN-SUFFIX / domain_suffix）
  full:host.example    只匹配这一个主机名（DOMAIN / domain）
  upstream:<类别>      合并 v2fly/domain-list-community 的 data/<类别> 作兜底
  # 开头为注释

社区规则只补漏：你写的条目优先；社区条目里落在 source/exclude.txt 的域名、
带 @ads 标记的条目、keyword/regexp 条目都会丢掉；已被别的后缀覆盖的条目会去重。
拉取社区规则失败时整个构建失败，不会生成不完整的文件。
"""
import json
import shutil
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "source"
OUT = ROOT / "rules"
UPSTREAM = "https://raw.githubusercontent.com/v2fly/domain-list-community/master/data/"
_cache = {}


def strip(raw):
    return raw.split("#", 1)[0].strip().lower()


def under(host, suffixes):
    """host 等于某个后缀，或是它的子域。"""
    return any(host == s or host.endswith("." + s) for s in suffixes)


def fetch(cat):
    if cat not in _cache:
        with urllib.request.urlopen(UPSTREAM + cat, timeout=30) as r:
            _cache[cat] = r.read().decode("utf-8")
    return _cache[cat]


def upstream(cat, seen=None):
    """返回 v2fly 某类别（含 include）里的 (suffix, full)，跳过 keyword/regexp/@ads。"""
    seen = seen if seen is not None else set()
    if cat in seen:
        return [], []
    seen.add(cat)
    suffix, full = [], []
    for raw in fetch(cat).splitlines():
        line = strip(raw)
        if not line:
            continue
        parts = line.split()
        entry, attrs = parts[0], parts[1:]
        if "@ads" in attrs:
            continue
        if entry.startswith("include:"):
            if any(a.startswith("@") for a in entry.split(":", 1)[1].split()[1:]):
                continue
            s, f = upstream(entry.split(":", 1)[1], seen)
            suffix += s
            full += f
        elif entry.startswith("full:"):
            full.append(entry[5:])
        elif entry.startswith("domain:"):
            suffix.append(entry[7:])
        elif ":" in entry:  # keyword: / regexp: 太宽或客户端不通用
            continue
        else:
            suffix.append(entry)
    return suffix, full


def load_exclude():
    path = SRC / "exclude.txt"
    if not path.exists():
        return []
    return [l for l in map(strip, path.read_text(encoding="utf-8").splitlines()) if l]


def parse(path, exclude):
    suffix, full, cats, seen = [], [], [], set()
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = strip(raw)
        if not line:
            continue
        if line.startswith("upstream:"):
            cats.append(line[9:].strip())
            continue
        kind, name = ("full", line[5:]) if line.startswith("full:") else ("suffix", line)
        if (kind, name) in seen:
            raise SystemExit(f"{path}: 重复条目 {raw!r}")
        seen.add((kind, name))
        (full if kind == "full" else suffix).append(name)
    own = len(suffix) + len(full)
    for cat in cats:
        us, uf = upstream(cat)
        suffix += [d for d in us if not under(d, exclude)]
        full += [d for d in uf if not under(d, exclude)]
    suffix, full = dedupe(suffix, full)
    return suffix, full, len(suffix) + len(full) - own


def dedupe(suffix, full):
    """保持顺序去重；去掉已被更短后缀覆盖的后缀，以及已被后缀覆盖的单个主机。"""
    suffix = list(dict.fromkeys(suffix))
    suffix = [s for s in suffix if not under(s, [t for t in suffix if t != s])]
    full = [f for f in dict.fromkeys(full) if not under(f, suffix)]
    return suffix, full


def write(out, name, label, suffix, full):
    rules = [f"DOMAIN,{d}" for d in full] + [f"DOMAIN-SUFFIX,{d}" for d in suffix]
    header = (f"# {label}，由 scripts/build.py 自动生成，请勿手改。"
              f"DOMAIN: {len(full)}  DOMAIN-SUFFIX: {len(suffix)}\n")
    (out / f"{name}.list").write_text(header + "\n".join(rules) + "\n", encoding="utf-8")
    (out / f"{name}.yaml").write_text(
        header + "payload:\n" + "".join(f"  - {r}\n" for r in rules), encoding="utf-8")
    rule = {}
    if full:
        rule["domain"] = full
    if suffix:
        rule["domain_suffix"] = suffix
    (out / f"{name}.json").write_text(
        json.dumps({"version": 2, "rules": [rule]}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8")


def main():
    exclude = load_exclude()
    results = {}
    # 先全部算完再写文件，拉取失败时不留下半成品
    for cat in sorted(p for p in SRC.iterdir() if p.is_dir()):
        for path in sorted(cat.glob("*.txt")):
            if path.stem == "all":
                raise SystemExit(f"{path}: all 是合并文件的保留名")
            results[(cat.name, path.stem)] = parse(path, exclude)
    if OUT.exists():
        shutil.rmtree(OUT)
    cats = sorted({c for c, _ in results})
    for cat in cats:
        out = OUT / cat
        out.mkdir(parents=True)
        all_suffix, all_full = [], []
        for (c, name), (suffix, full, added) in sorted(results.items()):
            if c != cat:
                continue
            write(out, name, f"{cat}/{name}", suffix, full)
            all_suffix += suffix
            all_full += full
            print(f"{cat}/{name}: {len(full)} DOMAIN, {len(suffix)} DOMAIN-SUFFIX（社区补充 {added}）")
        all_suffix, all_full = dedupe(all_suffix, all_full)
        write(out, "all", f"{cat} 全部合并", all_suffix, all_full)
        print(f"{cat}/all: {len(all_full)} DOMAIN, {len(all_suffix)} DOMAIN-SUFFIX")


if __name__ == "__main__":
    main()
