# fal.ai model catalog snapshot

Generated: 2026-12-20 by `falg catalog` (released since 2026-06-23; categories: text-to-image, image-to-image).

> **Don't pick models from memory**: names and versions change every month. Use this
> file if it is fresh (under 30 days old); otherwise run `falg catalog` first.
> Check an endpoint's inputs with `falg schema <endpoint>` before adding it to the registry.

Prices come from fal's pricing API, as reported (`unit` varies: per image, per
megapixel, or fal's generic `units`). Confirm on the model page before relying on them.

## Registry check

These are the models falg knows (`src/falg/models.json`). The last column lists newer
catalog entries from the same family; consider upgrading to them.

| registry name | mode | endpoint | released | price | newer in family |
|---|---|---|---|---|---|
| seedream-5-pro | generate | `bytedance/seedream/v5/pro/text-to-image` | 2026-07-07 | $0.0675 / units | `bytedance/seedream/v5/pro/us/text-to-image` (2026-11-14), `bytedance/seedream/v5.5/text-to-image` (2026-11-11), `bytedance/seedream/v5/flash/text-to-image` (2026-09-23), `bytedance/seedream/v5/lite/text-to-image` (2026-07-08) |
| seedream-5-pro | edit | `bytedance/seedream/v5/pro/edit` | 2026-07-07 | $0.0675 / units | `bytedance/seedream/v5/pro/us/edit` (2026-11-14), `bytedance/seedream/v5.5/layerize` (2026-11-11), `bytedance/seedream/v5.5/edit` (2026-11-11), `bytedance/seedream/v5/flash/layerize` (2026-09-23) |
| flux-3 | generate | `blackforestlabs/flux-3/text-to-image` | 2026-10-01 | $0.048 / images | `blackforestlabs/flux-3.1/fast/text-to-image` (2026-12-03), `blackforestlabs/flux-3.1/text-to-image` (2026-12-01), `blackforestlabs/flux-3/klein/text-to-image/lora` (2026-10-26), `blackforestlabs/flux-3/klein/base/text-to-image/lora` (2026-10-26) |
| flux-3 | edit | `blackforestlabs/flux-3/edit-image` | 2026-10-01 | $0.048 / images | `blackforestlabs/flux-3.1/fast/edit-image` (2026-12-03), `blackforestlabs/flux-3.1/edit-image` (2026-12-01), `blackforestlabs/flux-3/klein/edit-image/lora` (2026-10-26), `blackforestlabs/flux-3/klein/base/edit-image/lora` (2026-10-26) |
| nano-banana-2.1 | generate | `google/nano-banana-2.1` | 2026-10-06 | $1 / units | `google/nano-banana-3` (2026-12-08) |
| nano-banana-2.1 | edit | `google/nano-banana-2.1/edit` | 2026-10-06 | $1 / units | `google/nano-banana-3/upsample` (2026-12-08), `google/nano-banana-3/dense-perception` (2026-12-08), `google/nano-banana-3/segment` (2026-12-08), `google/nano-banana-3/layer-decomposition` (2026-12-08) |
| gpt-image-2.5 | generate | `openai/gpt-image-2.5/flare/text-to-image` | 2026-09-08 | $1 / units | `openai/gpt-image-2.6/sunburst/text-to-image` (2026-11-04), `openai/gpt-image-2.6/flare/text-to-image` (2026-11-04) |
| gpt-image-2.5 | edit | `openai/gpt-image-2.5/flare/edit` | 2026-09-08 | $1 / units | `openai/gpt-image-2.6/sunburst/edit` (2026-11-04), `openai/gpt-image-2.6/flare/edit` (2026-11-04) |
| gpt-image-2.6 | generate | `openai/gpt-image-2.6/flare/text-to-image` | 2026-11-04 | $1 / units |  |
| gpt-image-2.6 | edit | `openai/gpt-image-2.6/flare/edit` | 2026-11-04 | $1 / units |  |
| gpt-image-2.6-sunburst | generate | `openai/gpt-image-2.6/sunburst/text-to-image` | 2026-11-04 | $1 / units |  |
| gpt-image-2.6-sunburst | edit | `openai/gpt-image-2.6/sunburst/edit` | 2026-11-04 | $1 / units |  |
| gpt-image-2.5-sunburst | generate | `openai/gpt-image-2.5/sunburst/text-to-image` | 2026-09-08 | $1 / units | `openai/gpt-image-2.6/sunburst/text-to-image` (2026-11-04), `openai/gpt-image-2.6/flare/text-to-image` (2026-11-04) |
| nano-banana-pro | generate | `fal-ai/nano-banana-pro` | 2025-11-20 | $0.15 / images |  |
| nano-banana-pro | edit | `fal-ai/nano-banana-pro/edit` | 2025-11-20 | $0.15 / images |  |
| seedream-5-lite | generate | `bytedance/seedream/v5/lite/text-to-image` | 2026-07-08 | $0.035 / images | `bytedance/seedream/v5/pro/us/text-to-image` (2026-11-14), `bytedance/seedream/v5.5/text-to-image` (2026-11-11), `bytedance/seedream/v5/flash/text-to-image` (2026-09-23) |
| seedream-5-flash | generate | `bytedance/seedream/v5/flash/text-to-image` | 2026-09-23 | $0.027 / images | `bytedance/seedream/v5/pro/us/text-to-image` (2026-11-14), `bytedance/seedream/v5.5/text-to-image` (2026-11-11) |
| ideogram-4.5 | generate | `ideogram/v4.5` | 2026-09-30 | $0.001 / units | `ideogram/v4.6` (2026-11-18), `ideogram/vector/text-to-vector` (2026-10-22) |
| recraft-vector | generate | `fal-ai/recraft/v4.1/pro/text-to-vector` | 2026-05-14 | $0.3 / images | `recraft/v4.1/flash/v2/text-to-image` (2026-11-14), `recraft/v4.1/flash/text-to-image` (2026-09-20), `recraft/v4/style/pro/text-to-vector` (2026-08-26), `recraft/v4/style/pro/text-to-image` (2026-08-26) |

## text-to-image: 49 released since 2026-06-23

| released | endpoint | name | price | in registry |
|---|---|---|---|---|
| 2026-12-15 | `meta/muse-image-2` | Muse Image 2 | $0.01 / images |  |
| 2026-12-08 | `google/nano-banana-3` | Nano Banana 3 | $1 / units |  |
| 2026-12-03 | `blackforestlabs/flux-3.1/fast/text-to-image` | Flux 3.1 Image Fast | $0.015 / images |  |
| 2026-12-01 | `blackforestlabs/flux-3.1/text-to-image` | Flux 3.1 Image | $0.03 / images |  |
| 2026-11-24 | `krea/v3/text-to-image/lora` | Krea 3 Text to Image LoRA | $0.05 / megapixels |  |
| 2026-11-18 | `ideogram/v4.6` | Ideogram 4.6 Text to Image | $0.001 / units |  |
| 2026-11-17 | `kling/v4/long-image` | Kling Image V4 Long Image | $0.235 / units |  |
| 2026-11-16 | `speridlabs/iris-z/small/text-to-rgbd` | Iris-Z Small Text to RGB-D | $0.05 / megapixels |  |
| 2026-11-16 | `speridlabs/iris-z/small/text-to-image` | Iris-Z Small Text to Image | $0.03 / megapixels |  |
| 2026-11-16 | `speridlabs/iris-z/text-to-rgbd` | Iris-Z Text to RGB-D | $0.14 / megapixels |  |
| 2026-11-16 | `speridlabs/iris-z/text-to-image` | Iris-Z Text to Image | $0.1 / megapixels |  |
| 2026-11-14 | `bytedance/seedream/v5/pro/us/text-to-image` | Seedream 5.0 Pro US Text to Image | $0.0675 / units |  |
| 2026-11-14 | `microsoft/mai-image-2.7/flash/text-to-image` | MAI-Image-2.7 Flash | $1 / units |  |
| 2026-11-14 | `microsoft/mai-image-2.7/text-to-image` | MAI-Image-2.7 | $1 / units |  |
| 2026-11-14 | `recraft/v4.1/flash/v2/text-to-image` | Recraft V4.1 Flash V2 Text to Image | $0.007 / images |  |
| 2026-11-11 | `kling/v4/text-to-image` | Kling Image V4 Text to Image | $0.063 / units |  |
| 2026-11-11 | `bytedance/seedream/v5.5/text-to-image` | Seedream 5.5 Text to Image | $0.03 / units |  |
| 2026-11-10 | `minimax/h3-image/highspeed/text-to-image` | MiniMax H3 Image Highspeed Text to Image | $0.001 / units |  |
| 2026-11-10 | `minimax/h3-image/text-to-image` | MiniMax H3 Image Text to Image | $0.001 / units |  |
| 2026-11-04 | `openai/gpt-image-2.6/sunburst/text-to-image` | GPT Image 2.6 Sunburst Text to Image | $1 / units | yes |
| 2026-11-04 | `openai/gpt-image-2.6/flare/text-to-image` | GPT Image 2.6 Flare Text to Image | $1 / units | yes |
| 2026-10-26 | `blackforestlabs/flux-3/klein/text-to-image/lora` | FLUX 3 Klein Text to Image LoRA | $0.012 / megapixels |  |
| 2026-10-26 | `blackforestlabs/flux-3/klein/base/text-to-image/lora` | FLUX 3 Klein Base Text to Image LoRA | $0.035 / megapixels |  |
| 2026-10-22 | `ideogram/vector/text-to-vector` | Ideogram Vector | $0.01 / units |  |
| 2026-10-19 | `bria/fibo-2/generate` | Fibo 2.0 Generate | $0.04 / images |  |
| 2026-10-18 | `fal-ai/moss-image` | MOSS Image | $0.05 / megapixels |  |
| 2026-10-14 | `krea/v3/text-to-image` | Krea 3 Text to Image | $0.025 / megapixels |  |
| 2026-10-14 | `blackforestlabs/flux-3/klein/text-to-image` | FLUX.3 Klein | $0.009 / megapixels |  |
| 2026-10-06 | `google/nano-banana-2.1` | Nano Banana 2.1 | $1 / units | yes |
| 2026-10-01 | `blackforestlabs/flux-3/text-to-image` | Flux 3 Image | $0.048 / images | yes |
| 2026-09-30 | `ideogram/v4.5` | Ideogram V4.5 Text to Image | $0.001 / units | yes |
| 2026-09-23 | `bytedance/seedream/v5/flash/text-to-image` | Seedream | $0.027 / images | yes |
| 2026-09-20 | `recraft/v4.1/flash/text-to-image` | Recraft V4.1 Flash Text to Image | $0.007 / images |  |
| 2026-09-08 | `openai/gpt-image-2.5/sunburst/text-to-image` | GPT Image 2.5 Sunburst Text to Image | $1 / units | yes |
| 2026-09-08 | `openai/gpt-image-2.5/flare/text-to-image` | GPT Image 2.5 Flare Text to Image | $1 / units | yes |
| 2026-08-26 | `recraft/v4/style/pro/text-to-vector` | Recraft V4 Styles Pro Text to Vector | $0.12 / images |  |
| 2026-08-26 | `recraft/v4/style/pro/text-to-image` | Recraft V4 Styles Pro Text to Image | $0.1 / images |  |
| 2026-08-26 | `recraft/v4/style/text-to-vector` | Recraft V4 Styles Text to Vector | $0.05 / images |  |
| 2026-08-26 | `recraft/v4/style/text-to-image` | Recraft V4 Styles Text to Image | $0.035 / images |  |
| 2026-08-21 | `meta/muse-image/text-to-image` | Meta Muse Image Text to Image | $0.01 / images |  |
| 2026-08-18 | `bria/fibo-gen-1.5/text-to-image` | Fibo Gen 1.5 Text to Image | $0.04 / images |  |
| 2026-08-06 | `xai/grok-imagine-image/v2.0/text-to-image` | Grok Imagine Image 2.0 | $0.01 / units |  |
| 2026-07-21 | `alibaba/qwen-image-3/text-to-image` | Qwen Image 3 Text to Image | $0.01 / units |  |
| 2026-07-10 | `fal-ai/krea-2/turbo/style` | Krea 2 Text to Image Turbo Style | $0.01 / megapixels |  |
| 2026-07-08 | `bytedance/seedream/v5/lite/text-to-image` | Seedream | $0.035 / images | yes |
| 2026-07-07 | `bytedance/seedream/v5/pro/text-to-image` | Seedream 5.0 Pro Text to Image | $0.0675 / units | yes |
| 2026-07-06 | `ideogram/v4/instant` | V4.0q [instant] | $0.005 / units |  |
| 2026-07-03 | `ideogram/v4/fast` | V4.0q [fast] | $0.007 / units |  |
| 2026-06-30 | `google/nano-banana-lite` | Nano Banana Lite | $1 / units |  |

## image-to-image: 74 released since 2026-06-23

| released | endpoint | name | price | in registry |
|---|---|---|---|---|
| 2026-12-17 | `pixelcut/expand` | Pixelcut Expand | $0.02 / images |  |
| 2026-12-15 | `meta/muse-image-2/edit` | Muse Image 2 Edit  | $0.01 / images |  |
| 2026-12-09 | `recraft/remove-background` | Recraft Remove Background | $0.01 / images |  |
| 2026-12-08 | `google/nano-banana-3/upsample` | Nano Banana 3 Upsample | $1 / units |  |
| 2026-12-08 | `google/nano-banana-3/dense-perception` | Nano Banana 3 Dense Perception | $1 / units |  |
| 2026-12-08 | `google/nano-banana-3/segment` | Nano Banana 3 Segment | $1 / units |  |
| 2026-12-08 | `google/nano-banana-3/layer-decomposition` | Nano Banana 3 Layer Decomposition | $1 / units |  |
| 2026-12-08 | `google/nano-banana-3/svg-layering` | Nano Banana 3 SVG Layering | $1 / units |  |
| 2026-12-08 | `google/nano-banana-3/edit` | Nano Banana 3 Edit | $1 / units |  |
| 2026-12-03 | `blackforestlabs/flux-3.1/fast/edit-image` | Flux 3.1 Image Fast | $0.015 / images |  |
| 2026-12-03 | `kandinsky/image-sr/v2` | Kandinsky Image SR 2.0 | $0.001 / units |  |
| 2026-12-02 | `baidu/unlimited-svg` | Unlimited SVG | $0.1 / 1000 tokens |  |
| 2026-12-01 | `blackforestlabs/flux-3.1/edit-image` | Flux 3.1 Image | $0.03 / images |  |
| 2026-11-30 | `bria/upscale/image/exact` | Bria Upscale Exact | $0.08 / units |  |
| 2026-11-24 | `krea/v3/edit/lora` | Krea 3 Edit LoRA | $0.05 / megapixels |  |
| 2026-11-18 | `ideogram/v4.6/edit` | Ideogram 4.6 Edit | $0.001 / units |  |
| 2026-11-16 | `speridlabs/iris-z/small/depth-to-image` | Iris-Z Small Depth to Image | $0.05 / megapixels |  |
| 2026-11-16 | `speridlabs/iris-z/small` | Iris-Z Small Depth Estimation | $0.01 / units |  |
| 2026-11-16 | `speridlabs/iris-z/depth-to-image` | Iris-Z Depth to Image | $0.14 / megapixels |  |
| 2026-11-16 | `speridlabs/iris-z` | Iris-Z Depth Estimation | $0.01 / units |  |
| 2026-11-16 | `bria/rmbg-3` | RMBG-3.0 | $0.018 / images |  |
| 2026-11-14 | `bytedance/seedream/v5/pro/us/edit` | Seedream 5.0 Pro US Image Editing | $0.0675 / units |  |
| 2026-11-14 | `microsoft/mai-image-2.7/flash/edit` | MAI-Image-2.7 Flash Edit | $1 / units |  |
| 2026-11-14 | `microsoft/mai-image-2.7/edit` | MAI-Image-2.7 Edit | $1 / units |  |
| 2026-11-14 | `recraft/vectorize/pro` | Recraft Vectorize Pro | $0.04 / images |  |
| 2026-11-11 | `kling/v4/image-to-image` | Kling Image V4 Image to Image | $0.063 / units |  |
| 2026-11-11 | `bytedance/seedream/v5.5/layerize` | Seedream 5.5 Layerize | $0.03 / units |  |
| 2026-11-11 | `bytedance/seedream/v5.5/edit` | Seedream 5.5 Edit | $0.03 / units |  |
| 2026-11-10 | `minimax/h3-image/highspeed/edit` | MiniMax H3 Image Highspeed Edit | $0.001 / units |  |
| 2026-11-10 | `minimax/h3-image/edit` | MiniMax H3 Image Edit | $0.001 / units |  |
| 2026-11-04 | `openai/gpt-image-2.6/sunburst/edit` | GPT Image 2.6 Sunburst Edit | $1 / units | yes |
| 2026-11-04 | `openai/gpt-image-2.6/flare/edit` | GPT Image 2.6 Flare Edit | $1 / units | yes |
| 2026-10-26 | `blackforestlabs/flux-3/klein/edit-image/lora` | FLUX 3 Klein Edit LoRA | $0.012 / megapixels |  |
| 2026-10-26 | `blackforestlabs/flux-3/klein/base/edit-image/lora` | FLUX 3 Klein Base Edit LoRA | $0.035 / megapixels |  |
| 2026-10-22 | `ideogram/vector/image-to-vector` | Ideogram Vector | $0.01 / units |  |
| 2026-10-19 | `bria/fibo-2/edit` | Fibo 2.0 Edit | $0.04 / images |  |
| 2026-10-14 | `krea/v3/edit` | Krea 3 Edit | $0.025 / megapixels |  |
| 2026-10-14 | `blackforestlabs/flux-3/klein/edit-image` | FLUX.3 Klein Image Editing | $0.009 / megapixels |  |
| 2026-10-10 | `bria/fibo-edit-1.5/expand` | Bria Expand (FIBO-Edit-1.5) | $0.04 / images |  |
| 2026-10-10 | `bria/guided-remove-background` | Bria Guided Remove Background | $0.03 / images |  |
| 2026-10-06 | `google/nano-banana-2.1/edit` | Nano Banana 2.1 Edit | $1 / units | yes |
| 2026-10-02 | `fal-ai/marigold-v2` | Marigold V2 Depth | $0.03 / images |  |
| 2026-10-01 | `blackforestlabs/flux-3/edit-image` | Flux 3 Image | $0.048 / images | yes |
| 2026-09-30 | `ideogram/v4.5/edit` | Ideogram V4.5 Edit | $0.001 / units |  |
| 2026-09-23 | `bytedance/seedream/v5/flash/layerize` | Seedream | $0.027 / images |  |
| 2026-09-23 | `bytedance/seedream/v5/flash/edit` | Seedream | $0.027 / images |  |
| 2026-09-17 | `bria/fibo-edit-1.5/virtual-try-on` | Bria Virtual Try-On (FIBO-Edit-1.5) | $0.04 / images |  |
| 2026-09-17 | `bria/fibo-edit-1.5/product-holding` | Bria Product Holding (FIBO-Edit-1.5) | $0.04 / images |  |
| 2026-09-08 | `openai/gpt-image-2.5/sunburst/edit` | GPT Image 2.5 Sunburst Edit  | $1 / units |  |
| 2026-09-08 | `openai/gpt-image-2.5/flare/edit` | GPT Image 2.5 Flare Edit | $1 / units | yes |
| 2026-09-07 | `bria/increase-resolution` | Bria Increase Resolution: Upscale Images up to 4x Without Losing Detail / fal | $0.04 / images |  |
| 2026-08-24 | `google/virtual-try-on` | Google Virtual Try On | $0.075 / images |  |
| 2026-08-21 | `meta/muse-image/edit` | Meta Muse Image Edit | $0.01 / images |  |
| 2026-08-18 | `bria/fibo-edit-1.5/edit` | Fibo Edit 1.5 Image Editing | $0.04 / images |  |
| 2026-08-11 | `topaz/upscale/image/generative` | Topaz Upscale Image Generative | $0.01 / units |  |
| 2026-08-11 | `topaz/sharpen/image` | Topaz Sharpen Image | $0.01 / units |  |
| 2026-08-11 | `topaz/denoise/image` | Topaz Denoise Image | $0.01 / units |  |
| 2026-08-11 | `topaz/restore/image` | Topaz Restore Image | $0.01 / units |  |
| 2026-08-11 | `topaz/upscale/image/transparent` | Topaz Upscale Image Transparent | $0.01 / units |  |
| 2026-08-11 | `topaz/upscale/image/creative` | Topaz Upscale Image Creative | $0.01 / units |  |
| 2026-08-11 | `topaz/upscale/image/precision` | Topaz Upscale Image Precision | $0.01 / units |  |
| 2026-08-11 | `topaz/adjust/image` | Topaz Adjust Image | $0.01 / units |  |
| 2026-08-06 | `bytedance/seedream/v5/pro/layerize` | Seedream 5.0 Pro Layerize | $0.03375 / images |  |
| 2026-08-06 | `xai/grok-imagine-image/v2.0/edit` | Grok Imagine Image 2.0 | $0.01 / units |  |
| 2026-07-31 | `hitem3d/hi3d/image-to-relief` | Hi3D Image to Relief | $0.02 / credits |  |
| 2026-07-29 | `fal-ai/ideogram/object-removal` | Ideogram Object Removal | $0.03 / images |  |
| 2026-07-28 | `fal-ai/feynobg` | Feynobg Background Remover | $0.001 / generations |  |
| 2026-07-28 | `pixelcut/product-photo` | Pixelcut Product Photo | $0.024 / images |  |
| 2026-07-21 | `alibaba/qwen-image-3/edit` | Qwen Image 3 Image Editing | $0.01 / units |  |
| 2026-07-13 | `bria/product-dimensions` | Bria Product Dimensions | $0.04 / images |  |
| 2026-07-08 | `bytedance/seedream/v5/lite/edit` | Seedream | $0.035 / images |  |
| 2026-07-07 | `bytedance/seedream/v5/pro/edit` | Seedream 5.0 Pro Image Editing | $0.0675 / units | yes |
| 2026-06-30 | `google/nano-banana-lite/edit` | Nano Banana Lite Edit | $1 / units |  |
| 2026-06-28 | `bria/extract-object` | Extract Object | $0.02 / images |  |
