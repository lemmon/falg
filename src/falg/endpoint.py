"""Use any fal endpoint as a model: read its input schema and build a registry-style spec.

The registry (models.json) is for short names, defaults and tuned params. A model released
after the last registry edit should still work with `run`, `gen` and `edit`, so `-m` and
`models` also take an endpoint id. falg reads the endpoint's schema for the size argument,
batching and image input, and fal's pricing API for the cost estimate.
"""

from __future__ import annotations

import re

from . import fal

# fal's standard image_size presets, by the aspect falg asks for (only exact ratios)
PRESETS = {"1:1": "square_hd", "4:3": "landscape_4_3", "3:4": "portrait_4_3",
           "16:9": "landscape_16_9", "9:16": "portrait_16_9"}
DEFAULT_PIXELS = 1024 * 1024  # for {width, height} sizes when the schema gives no pixel limit
MODE_SUFFIXES = {"text-to-image", "image-to-image", "edit", "edit-image"}
VERSION = re.compile(r"v?\d[\w.]*")
IMAGE_PARAMS = ("image_urls", "image_url")


def is_endpoint(ref) -> bool:
    return isinstance(ref, str) and "/" in ref


def _variants(p: dict) -> list[dict]:
    return p.get("anyOf") or p.get("oneOf") or [p]


def _enum(p: dict | None) -> list:
    return [v for x in _variants(p or {}) for v in x.get("enum", [])]


def _takes_width_height(p: dict, schemas: dict) -> bool:
    for x in _variants(p):
        ref = x.get("$ref", "").rsplit("/", 1)[-1]
        props = schemas.get(ref, {}).get("properties", {}) if ref else x.get("properties", {})
        if {"width", "height"} <= set(props):
            return True
    return False


def _max_pixels(description: str) -> int | None:
    """'Total pixels must be between 921600 and 4624220' -> 4624220."""
    m = re.search(r"pixels?[^.]*?between\s+([\d,_]+)\s+and\s+([\d,_]+)", description or "", re.I)
    limit = int(re.sub(r"[,_]", "", m.group(2))) if m else None
    return limit if limit and limit >= 512 * 512 else None  # smaller: a per-side or MP figure


def _maximum(p: dict) -> int | None:
    for x in _variants(p):
        if isinstance(x.get("maximum"), int):
            return x["maximum"]
    return None


def image_param(info: dict) -> str | None:
    props = info["schema"].get("properties", {})
    return next((k for k in IMAGE_PARAMS if k in props), None)


def spec_from_schema(endpoint: str, info: dict, mode: str) -> dict:
    """A registry spec ({endpoint, size, batch, params...}) inferred from an input schema."""
    schema, schemas = info["schema"], info.get("all", {})
    props, required = schema.get("properties", {}), set(schema.get("required", []))
    spec: dict = {"endpoint": endpoint}
    params: dict = {}

    img = image_param(info)
    if mode == "edit":
        if not img:
            raise ValueError(f"{endpoint} takes no input images")
        if img != "image_urls":
            spec["image_param"] = img
        if not any(x.get("type") == "array" for x in _variants(props[img])):
            spec["single_image"] = True
    elif img in required:
        raise ValueError(f"{endpoint} needs input images; pass them with -i (gen), "
                         "as SRC (edit) or under \"images\" (run)")

    if "aspect_ratio" in props:
        spec["size"] = "aspect"
        aspects = [a for a in _enum(props["aspect_ratio"]) if isinstance(a, str)]
        if aspects:
            spec["aspects"] = aspects
    elif "image_size" in props:
        p = props["image_size"]
        presets = [v for v in _enum(p) if isinstance(v, str)]
        exact = _takes_width_height(p, schemas)
        limit = _max_pixels(p.get("description", ""))
        if exact:  # any aspect; the pixel budget from the description, else fal's preset scale
            spec.update(size="px", pixels=limit or DEFAULT_PIXELS)
        elif any(v in presets for v in PRESETS.values()):
            enum_map = {a: v for a, v in PRESETS.items() if v in presets}
            auto = next((v for v in ("auto_2K", "auto") if v in presets), None)
            if auto:
                enum_map["auto"] = auto
            spec.update(size="enum", enum_map=enum_map)
    if "size" not in spec:
        spec["size"] = "none"

    two_k = next((v for v in _enum(props.get("resolution")) if str(v).lower() == "2k"), None)
    if two_k:  # the registry's convention: 2K where the endpoint offers it
        params["resolution"] = two_k
    if "png" in _enum(props.get("output_format")):
        params["output_format"] = "png"
    if "num_images" in props:
        spec["batch"] = True
        # always sent: an endpoint whose default is above 1 would bill images falg didn't plan
        params["num_images"] = 1
        cap = _maximum(props["num_images"])
        if cap:
            spec["max_batch"] = cap
    if params:
        spec["params"] = params
    return spec


EDIT_SEGMENTS = ("edit", "edit-image", "image-to-image")


def edit_candidates(endpoint: str) -> list[str]:
    """Where an edit endpoint usually sits next to a text-to-image one: the mode segment swapped
    (keeping variants after it, as in .../text-to-image/lora), or a segment added to a root id."""
    parts = endpoint.split("/")
    if "text-to-image" in parts:
        i = len(parts) - 1 - parts[::-1].index("text-to-image")
        return ["/".join([*parts[:i], seg, *parts[i + 1:]]) for seg in EDIT_SEGMENTS]
    if MODE_SUFFIXES & set(parts):
        return []
    return [f"{endpoint}/{seg}" for seg in EDIT_SEGMENTS]


def derive_name(endpoint: str, taken: set[str] | dict) -> str:
    """'bytedance/seedream/v5.5/text-to-image' -> 'seedream-v5.5'. The name goes into file names."""
    parts = [p for p in endpoint.strip("/").split("/") if p]
    on_fal_ai = parts[0] == "fal-ai" and len(parts) > 1
    if on_fal_ai:  # fal-ai/<model>/...: the next part is the model, not a vendor
        parts = parts[1:]
    if len(parts) > 1 and parts[-1] in MODE_SUFFIXES:
        parts = parts[:-1]
    full = parts
    if not on_fal_ai and len(parts) > 1 and not VERSION.fullmatch(parts[1]):
        parts = parts[1:]  # vendor/model/...: drop the vendor

    def clean(ps: list[str]) -> str:
        return re.sub(r"[^A-Za-z0-9._-]+", "-", "-".join(ps)).strip("-._").lower()[:64].rstrip("-._")

    lowered = {t.lower() for t in taken}
    for name in (clean(parts), clean(full)):
        if name and name not in lowered:
            return name
    return clean(full)  # clashes with a registry name: plan() reports it


def schema(endpoint: str) -> dict:
    try:
        return fal.input_schema(endpoint)
    except fal.FalError as e:
        raise ValueError(f"can't read the schema of {endpoint!r} ({e}); "
                         "check the id with `falg search`") from None


def price(endpoint: str, key: str | None) -> tuple[float | None, str | None]:
    """(USD per image, or None; a note when there's no usable price)."""
    if not key:
        return None, "no FAL_KEY for the pricing API"
    try:
        p = fal.prices([endpoint], key).get(endpoint)
    except fal.FalError as e:
        return None, f"pricing API failed: {e}"
    if not p or not isinstance(p.get("unit_price"), (int, float)):
        return None, "not in fal's pricing API"
    unit, amount = (p.get("unit") or "").lower(), p["unit_price"]
    if unit in ("image", "images"):
        return amount, None
    # estimates stay per image (see AGENTS.md): per-megapixel and fal's generic "units" aren't
    # (Seedream 5 Pro lists $0.0675/unit at ~$0.135 per image)
    return None, f"fal lists ${amount:g} / {unit or 'unit'}, not a per-image price"


def resolve(ref: str, mode: str, reg: dict, key: str | None) -> tuple[str, dict | None]:
    """An endpoint id -> (model name, a new registry entry or None).

    An endpoint already in the registry resolves to that entry, so its tuned params apply.
    Otherwise the entry is inferred from the schema; in edit mode a text-to-image endpoint
    is swapped for the edit endpoint next to it."""
    for name, entry in reg.items():
        own = (entry.get(mode) or {}).get("endpoint")
        generate = (entry.get("generate") or {}).get("endpoint")
        if own and (ref == own or (mode == "edit" and ref == generate)):
            return name, None

    endpoint, info = ref, schema(ref)
    if mode == "edit" and not image_param(info):
        tried = edit_candidates(ref)
        for cand in tried:
            try:
                cand_info = fal.input_schema(cand)
            except fal.FalError:
                continue
            if image_param(cand_info):
                endpoint, info = cand, cand_info
                break
        else:
            raise ValueError(f"{ref} takes no input images, and no edit endpoint was found next to it"
                             + (f" (tried {', '.join(tried)})" if tried else "")
                             + "; pass the edit endpoint itself (`falg search` lists them)")

    spec = spec_from_schema(endpoint, info, mode)
    usd, note = price(endpoint, key)
    if usd is not None:
        spec["price"] = usd
    elif note:
        spec["price_note"] = note
    return derive_name(ref, reg), {mode: spec}


def describe(spec: dict) -> str:
    """One line for the run log: what was read from the schema."""
    size = spec.get("size", "none")
    bits = {"px": lambda: f"image_size up to {spec['pixels'] / 1e6:.2f} MP",
            "aspect": lambda: "aspect_ratio",
            "enum": lambda: "image_size presets " + "/".join(k for k in spec.get("enum_map", {})),
            "none": lambda: "no size argument"}[size]()
    parts = [bits]
    if spec.get("batch"):
        parts.append(f"num_images up to {spec.get('max_batch', '?')}")
    if spec.get("params"):
        parts.append(", ".join(f"{k}={v}" for k, v in spec["params"].items()))
    parts.append(f"~${spec['price']:.3f}/image" if "price" in spec else "no price")
    return "; ".join(parts)
