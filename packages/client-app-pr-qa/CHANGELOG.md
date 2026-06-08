# Changelog

## 0.1.2

- Improve `sync` push failure handling to detect non-fast-forward rejections and show concrete recovery steps (`fetch`, `log --left-right`, `rebase` or `merge`, then rerun sync).
- Add coverage for the non-fast-forward error path in `v1_flows` tests.
