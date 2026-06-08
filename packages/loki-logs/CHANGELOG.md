# Changelog

## 0.1.2

- Improve `sync` push failures by detecting non-fast-forward rejections and surfacing recovery steps (`fetch`, inspect divergence, rebase or merge, retry sync).
- Add a regression test covering the non-fast-forward push error path and its recovery guidance.
