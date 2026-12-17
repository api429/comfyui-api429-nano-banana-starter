# ComfyUI + API429 Nano Banana 2 & Nano Banana 3 Starter Pack (`POST /v1/images/generations`)

## Try it offline

Validate the bundled workflow before importing it into ComfyUI.

```sh
python3 -B verify_comfyui_workflow.py
```

![Excerpt from the offline run](offline-preview.png)

[Open the guide](https://api429.com/nano-banana-api?utm_source=github&utm_medium=readme&utm_campaign=comfyui-api429-nano-banana-starter&utm_content=quickstart#comfyui)

**Gemini и Nano Banana API для генерации картинок — API429** / **Gemini & Nano Banana Image Generation API — API429**

Self-contained reference pack for running **`ComfyUI-API429`** (`comfyui-api429`) custom nodes and generating images with **`gemini-3.1-flash-image`** (Nano Banana 2) and **`gemini-nano-banana-3`** (Nano Banana 3) without downloading multi-gigabyte local model weights.

## Canonical Links & Documentation

- **RU ComfyUI & Nano Banana API Guide:** [https://api429.com/nano-banana-api#comfyui](https://api429.com/nano-banana-api?utm_source=github&utm_medium=readme&utm_campaign=comfyui-api429-nano-banana-starter&utm_content=guide#comfyui)
- **EN ComfyUI & Nano Banana API Guide:** [https://api429.com/en/nano-banana-api#comfyui](https://api429.com/en/nano-banana-api?utm_source=github&utm_medium=readme&utm_campaign=comfyui-api429-nano-banana-starter&utm_content=guide#comfyui)
- **Image Generation API Hub:** [https://api429.com/image-api](https://api429.com/image-api?utm_source=github&utm_medium=readme&utm_campaign=comfyui-api429-nano-banana-starter&utm_content=guide)
- **Nano Banana Pricing Comparison:** [https://api429.com/compare/nano-banana-pricing](https://api429.com/compare/nano-banana-pricing?utm_source=github&utm_medium=readme&utm_campaign=comfyui-api429-nano-banana-starter&utm_content=guide)
- **Comfy Registry Package:** [https://registry.comfy.org/publishers/api429/nodes/comfyui-api429](https://registry.comfy.org/publishers/api429/nodes/comfyui-api429)

---

## Verified Image Generation Pricing on API429

### 1. `gemini-3.1-flash-image` (Nano Banana 2) — Per-Image Resolution Tiers

| Resolution Tier | Example Output Dimensions | API429 Price per Image | Wire Endpoint |
|---|---|---|---|
| **`1K`** | `1024x1024` | **$0.0201** | `POST https://gateway.api429.com/v1/images/generations` |
| **`2K`** | `2048x2048` | **$0.0303** | `POST https://gateway.api429.com/v1/images/generations` |
| **`4K`** | `4096x4096` | **$0.0453** | `POST https://gateway.api429.com/v1/images/generations` |

### 2. `gemini-nano-banana-3` (Nano Banana 3) — Per-Image Resolution Tiers

| Resolution Tier | Example Output Dimensions | API429 Price per Image | Wire Endpoint |
|---|---|---|---|
| **`1K`** | `1024x1024` | **$0.01008** | `POST https://gateway.api429.com/v1/images/generations` |
| **`2K`** | `2048x2048` | **$0.01512** | `POST https://gateway.api429.com/v1/images/generations` |
| **`4K`** | `4096x4096` | **$0.0339** | `POST https://gateway.api429.com/v1/images/generations` |
| **`8K`** | `8192x8192` | **$0.10206** | `POST https://gateway.api429.com/v1/images/generations` |

- Token rates for `gemini-nano-banana-3`: **$0.45 / 1M** input tokens, **$2.25 / 1M** output tokens.
- Alias model ID for Nano Banana 2: `gemini-nano-banana-2` (**$0.0201** at `1K`).

> **Payment & Test Balance Terms:** Russian bank card in the client dashboard, B2B bank transfer invoice with closing accounting documents, USDT and TON top-ups, and a **$10 test balance** for subscribing to our Telegram channel via [@api429bonus_bot](https://t.me/api429bonus_bot).

---

## Installing `ComfyUI-API429` & Safe Credential Setup

1. **Install the custom node inside `ComfyUI/custom_nodes/`:**
   ```bash
   cd ComfyUI/custom_nodes
   git clone https://github.com/veresk06/comfyui-api429.git ComfyUI-API429
   ```
2. **Pass `API429_API_KEY` via the server environment (Zero Hardcoded Keys in Workflow JSON):**
   Never type your secret key into a workflow node widget where it gets embedded into exported `.json` files or PNG metadata. Export `API429_API_KEY` in the shell before launching ComfyUI:
   ```bash
   read -rs -p "API429 Key: " API429_API_KEY && echo
   export API429_API_KEY
   python3 main.py
   ```
3. **Import `workflow-nano-banana-2-api429.json`:**
   Drag and drop `workflow-nano-banana-2-api429.json` into the ComfyUI canvas. It wires **`API429NanoBananaGenerate`** (`model: "gemini-3.1-flash-image"`, `size: "1024x1024"`, `resolution_tier: "1K"`) directly into the standard **`SaveImage`** node (`IMAGE` link).

---

## Offline Workflow & Cost Validator (`verify_comfyui_workflow.py`)

Run the standalone Python 3.10+ stdlib validator to check `workflow-nano-banana-2-api429.json` for zero hardcoded secrets, valid node-link topology, and exact batch cost math for `gemini-3.1-flash-image` (`$0.0201` at `1K`, `$0.0303` at `2K`, `$0.0453` at `4K`) and `gemini-nano-banana-3` (`$0.01008` at `1K`, `$0.01512` at `2K`, `$0.0339` at `4K`, `$0.10206` at `8K`):

```bash
python3 -B verify_comfyui_workflow.py
```
