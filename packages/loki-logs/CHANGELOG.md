# Changelog

## 0.1.1

- Improve `sync` push failure handling by detecting non-fast-forward rejections and returning recovery steps with concrete `git` commands.
- Add coverage for the non-fast-forward push error path in `v1_flows` tests.
