# Homebrew tap for DeepSeek Harness Qwen

Install the [ec-jt desktop build](https://github.com/ec-jt/deepseek-harness/releases) on an Apple Silicon Mac with macOS Sonoma or newer.

```sh
brew install --cask ec-jt/tap/deepseek-harness-qwen
```

The Qwen cask and the upstream `deepseek-harness` cask both install `DeepSeek Harness.app`. Choose one. If you installed a copy by hand, quit the app and move that copy out of Applications first. Keep your settings folder.

## Update

Quit DeepSeek Harness first, then run these commands.

```sh
brew update
brew upgrade --cask ec-jt/tap/deepseek-harness-qwen
```

The cask tracks the fork’s Qwen releases, including prereleases. A daily GitHub Actions check verifies the DMG and checksum file digests recorded by GitHub before updating the pinned version. You can also [run the check manually](https://github.com/ec-jt/homebrew-tap/actions/workflows/update-cask.yml). Homebrew checks the downloaded DMG against the pinned SHA-256 when you install or upgrade.

## First launch

The app is ad hoc signed and has no Apple notarization. macOS may ask for approval. Review the release before allowing it to run. The model server runs separately. The app defaults to `http://127.0.0.1:8000/v1` with model ID `qwen4`. See the [configuration guide](https://github.com/ec-jt/deepseek-harness/blob/master/apps/desktop/README.md#package) for details. Prompts, tool outputs and requested screenshots go to the configured server.

The app reads `~/Library/Application Support/DeepSeek Harness/qwen-local/endpoint.json`. The cask leaves this folder alone. Open **Plugins → Computer use** to request Accessibility and Screen Recording for **DSH Computer Use Dev**. Check these permissions again after upgrades.

## Uninstall

```sh
brew uninstall --cask ec-jt/tap/deepseek-harness-qwen
```

The settings and session files remain in Application Support.
