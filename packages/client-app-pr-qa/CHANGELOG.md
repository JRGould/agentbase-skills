# Changelog

## 0.1.1

- Improve `agentbase skills sync` push failure handling for non-fast-forward rejections.
- Detect common non-fast-forward git push stderr patterns and show recovery steps with concrete `git -C` commands.
- Add regression coverage for the new error message and recovery guidance.
