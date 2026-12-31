# 源文件说明

每个分类一个文件夹，文件夹里每家公司或服务一个 `.txt`。只改这里，然后运行 `python3 scripts/build.py`。

每行一条：

- `example.com`：域名及其所有子域（DOMAIN-SUFFIX / domain_suffix）
- `full:host.example`：只匹配这一个主机名（DOMAIN / domain）
- `#` 开头是注释

AI 分类参考了 v2fly/domain-list-community、MetaCubeX/meta-rules-dat、blackmatrix7/ios_rule_script。
stripe.com、sentry.io、intercom.io、auth0.com、algolia.net、www.bing.com、datadog 通用上报域名这类多家网站共用的服务刻意不收，免得无关流量也走 AI 节点。
