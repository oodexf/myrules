# 源文件说明

每个分类一个文件夹，文件夹里每家公司或服务一个 `.txt`。只改这里，然后运行 `python3 scripts/build.py`。

每行一条：

- `example.com`：域名及其所有子域（DOMAIN-SUFFIX / domain_suffix）
- `full:host.example`：只匹配这一个主机名（DOMAIN / domain）
- `upstream:<类别>`：合并 v2fly/domain-list-community 的 `data/<类别>` 兜底
- `#` 开头是注释

AI 分类参考了 v2fly/domain-list-community、MetaCubeX/meta-rules-dat、blackmatrix7/ios_rule_script。
多家网站共用的服务（stripe、sentry、bing 等）刻意不收；社区规则里的这类域名由 `exclude.txt` 剔除。
