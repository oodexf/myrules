#!/usr/bin/env python3
"""把 source/<分类>/<名称>.txt 生成为 rules/<分类>/<名称>.{yaml,list,json}，
并把同一分类下的所有文件合并成 rules/<分类>/all.{yaml,list,json}。

源文件每行一条：
  example.com        域名及其所有子域（DOMAIN-SUFFIX / domain_suffix）
  full:host.example  只匹配这一个主机名（DOMAIN / domain）
  # 开头为注释
"""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "source"
OUT = ROOT / "rules"


def parse(path):
    suffix, full, seen = [], [], set()
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip().lower()
        if not line:
            continue
        kind, name = ("full", line[5:]) if line.startswith("full:") else ("suffix", line)
        if (kind, name) in seen:
            raise SystemExit(f"{path}: 重复条目 {raw!r}")
        seen.add((kind, name))
        (full if kind == "full" else suffix).append(name)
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
    if OUT.exists():
        shutil.rmtree(OUT)
    for cat in sorted(p for p in SRC.iterdir() if p.is_dir()):
        out = OUT / cat.name
        out.mkdir(parents=True)
        all_suffix, all_full = [], []
        for path in sorted(cat.glob("*.txt")):
            if path.stem == "all":
                raise SystemExit(f"{path}: all 是合并文件的保留名")
            suffix, full = parse(path)
            write(out, path.stem, f"{cat.name}/{path.stem}", suffix, full)
            all_suffix += [d for d in suffix if d not in all_suffix]
            all_full += [d for d in full if d not in all_full]
            print(f"{cat.name}/{path.stem}: {len(full)} DOMAIN, {len(suffix)} DOMAIN-SUFFIX")
        write(out, "all", f"{cat.name} 全部合并", all_suffix, all_full)
        print(f"{cat.name}/all: {len(all_full)} DOMAIN, {len(all_suffix)} DOMAIN-SUFFIX")


if __name__ == "__main__":
    main()
