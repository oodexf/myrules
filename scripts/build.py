#!/usr/bin/env python3
"""把 source/<名称>.txt 生成为 rules/<名称>/ 下的 Mihomo、Surge、sing-box 三种格式。

源文件每行一条：
  example.com        域名及其所有子域（DOMAIN-SUFFIX / domain_suffix）
  full:host.example  只匹配这一个主机名（DOMAIN / domain）
  # 开头为注释
"""
import json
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
            raise SystemExit(f"{path.name}: 重复条目 {raw!r}")
        seen.add((kind, name))
        (full if kind == "full" else suffix).append(name)
    return suffix, full


def build(path):
    name = path.stem
    suffix, full = parse(path)
    rules = [f"DOMAIN,{d}" for d in full] + [f"DOMAIN-SUFFIX,{d}" for d in suffix]
    header = (f"# {name} 规则集，由 source/{path.name} 自动生成，请勿手改。"
              f"DOMAIN: {len(full)}  DOMAIN-SUFFIX: {len(suffix)}\n")
    out = OUT / name
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{name}.list").write_text(header + "\n".join(rules) + "\n", encoding="utf-8")
    (out / f"{name}.yaml").write_text(
        header + "payload:\n" + "".join(f"  - {r}\n" for r in rules), encoding="utf-8")
    rule = {}
    if full:
        rule["domain"] = full
    if suffix:
        rule["domain_suffix"] = suffix
    singbox = {"version": 2, "rules": [rule]}
    (out / f"{name}.json").write_text(
        json.dumps(singbox, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{name}: {len(full)} DOMAIN, {len(suffix)} DOMAIN-SUFFIX")


def main():
    for path in sorted(SRC.glob("*.txt")):
        build(path)


if __name__ == "__main__":
    main()
