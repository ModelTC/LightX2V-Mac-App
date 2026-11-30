# LightX2V <img src="Sources/LightX2VApp/Resources/BrandMark.png" alt="" width="36" height="36" align="absmiddle">

A native macOS app for local image generation with [Qwen-Image-2.1-Turbo](https://huggingface.co/Qwen/Qwen-Image-2.1-Turbo) on Apple Silicon. It uses [LightX2V](https://github.com/ModelTC/LightX2V) for image inference and [llama.cpp](https://github.com/ggml-org/llama.cpp) for optional prompt enhancement, with a simple interface for text-to-image and image-to-image creation. Verified on an Apple M4 Pro with 24GB of unified memory.

## Download

| Channel | Apple Silicon · macOS 14+ | Commit | Date (UTC+8) |
| --- | --- | --- | --- |
| Latest | [Download Latest APP](https://github.com/ModelTC/LightX2V-Mac-App/releases/download/latest/LightX2V-APP-macOS-arm64.dmg) | [`abb19ce`](https://github.com/ModelTC/LightX2V-Mac-App/commit/abb19ce7bc10e315c06a05185d04790d13b02171) | 2026-11-30 17:28 |
| Stable | [⬇️ Download Stable APP](https://github.com/ModelTC/LightX2V-Mac-App/releases/download/stable/LightX2V-APP-macOS-arm64.dmg) · **⭐ Recommended** | [`abb19ce`](https://github.com/ModelTC/LightX2V-Mac-App/commit/abb19ce7bc10e315c06a05185d04790d13b02171) | 2026-11-30 17:28 |

The app bundles LightX2V source and llama.cpp. Model weights and a compatible Python environment are prepared separately in the app.

Open the DMG and drag LightX2V into Applications. The ZIP is used for in-app updates. Updating Stable replaces its previous package; ordinary builds only update Latest.

[Promote Latest to Stable](https://github.com/ModelTC/LightX2V-Mac-App/actions/workflows/promote-stable.yml)

**First launch on macOS:** macOS may block the app because the developer cannot be verified. After attempting to open it, go to **System Settings → Privacy & Security**, scroll down, and click **Open Anyway** for LightX2V. Authenticate if prompted, then confirm **Open**. Only do this for an app downloaded from this repository's releases.

### Supported models

- [Qwen-Image-2.1-Turbo](https://huggingface.co/Qwen/Qwen-Image-2.1-Turbo)
- [Qwen-Image-2.1-Turbo-INT8](https://huggingface.co/lightx2v/Qwen-Image-2.1-Turbo-INT8) requires macOS 26.4+ for [INT8 Metal inference](docs/qwen-int8-metal.md).
- [Qwen-Image-2.1-PE-T2I-GGUF-Q8_0](https://huggingface.co/lightx2v/Qwen-Image-2.1-PE-T2I-GGUF-Q8_0)
- [Qwen-Image-2.1-PE-I2I-GGUF-Q8_0](https://huggingface.co/lightx2v/Qwen-Image-2.1-PE-I2I-GGUF-Q8_0)

## Build from source

Use an Apple toolchain with SwiftUI support. If the standalone Command Line Tools report that the SwiftUIMacros plugin is missing, select a matching full Xcode installation with `export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer` in your build shell. Then run:

```bash
git clone https://github.com/ModelTC/LightX2V-Mac-App.git
cd LightX2V-Mac-App
bash scripts/build.sh
open "dist/LightX2V.app"
```
