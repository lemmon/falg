"""Planner tests: prompt expansion, sizes, cost estimates, validation. No network."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from falg import fal
from falg.plan import build_args, combos, plan, render, size_args

HERE = Path(__file__).parent

# keep a developer's ~/.config/falg/models.json (e.g. price overrides) out of the tests
_home = tempfile.TemporaryDirectory()
_home_patch = mock.patch.object(fal, "CONFIG_DIR", Path(_home.name))


def setUpModule():
    _home_patch.start()


def tearDownModule():
    _home_patch.stop()
    _home.cleanup()


class TestPrompts(unittest.TestCase):
    def test_axes_constants_and_overrides(self):
        cfg = {
            "template": ["{subject}.", "Style: {style} {bg}"],
            "vars": {
                "subject": {"fox": "A fox", "owl": "An owl"},
                "style": {"riso": "Riso.", "ink": {"text": "Ink.", "set": {"bg": "On black."}}},
                "bg": ["On", "white."],
            },
        }
        got = {c["label"]: c["prompt"] for c in combos(cfg)}
        self.assertEqual(got["fox__riso"], "A fox. Style: Riso. On white.")
        self.assertEqual(got["owl__ink"], "An owl. Style: Ink. On black.")
        self.assertEqual(len(got), 4)

    def test_only_filters_and_validates(self):
        cfg = {"vars": {"s": {"a": "A", "b": "B"}}, "template": "{s}"}
        self.assertEqual([c["label"] for c in combos(cfg, {"s": {"b"}})], ["b"])
        with self.assertRaises(ValueError):
            combos(cfg, {"s": {"zzz"}})
        with self.assertRaises(ValueError):
            combos(cfg, {"nope": {"a"}})

    def test_nested_and_unresolved_variables(self):
        self.assertEqual(render("{a}", {"a": "x {b}", "b": "y"}), "x y")
        c = combos({"template": "{a} {missing}", "vars": {"a": "x"}})[0]
        self.assertEqual(c["unresolved"], ["missing"])
        c = combos({"template": "{a}", "vars": {"a": "{b}", "b": "{a}"}})[0]  # a cycle
        self.assertTrue(c["unresolved"])

    def test_label_collision_is_rejected(self):
        cfg = {"vars": {"s": {"A B": "1", "a-b": "2"}}, "template": "{s}"}
        with self.assertRaises(ValueError):
            combos(cfg)

    def test_long_labels_are_shortened_but_stay_unique(self):
        long = "x" * 48
        axes = {f"a{i}": {long: "t", long[:-1] + "y": "u"} for i in range(6)}
        cs = combos({"vars": axes, "template": "{a0}"})
        labels = [c["label"] for c in cs]
        self.assertEqual(len(set(labels)), len(labels))
        name = f"{labels[0]}__{'m' * 64}__9999.sidecar.json"
        self.assertLess(len(name.encode()), 255)

    def test_prompts_string_is_rejected_not_split_into_characters(self):
        with self.assertRaises(ValueError):
            combos({"prompts": "a red fox"})

    def test_prompts_list_shortcut(self):
        self.assertEqual([c["label"] for c in combos({"prompts": ["x", "y"]})], ["p01", "p02"])


class TestSizesAndArgs(unittest.TestCase):
    def test_px_sizes_are_multiples_of_16_within_budget(self):
        spec = {"size": "px", "pixels": 2048 * 2048}
        self.assertEqual(size_args(spec, "1:1"), {"image_size": {"width": 2048, "height": 2048}})
        self.assertEqual(size_args(spec, "3:2"), {"image_size": {"width": 2496, "height": 1664}})
        wh = size_args({"size": "px", "pixels": 4596736}, "16:9")["image_size"]
        self.assertTrue(wh["width"] % 16 == 0 and wh["height"] % 16 == 0)
        self.assertLessEqual(wh["width"] * wh["height"], 4596736)

    def test_enum_and_aspect_modes(self):
        self.assertEqual(size_args({"size": "aspect"}, "3:2"), {"aspect_ratio": "3:2"})
        with self.assertRaises(ValueError):
            size_args({"size": "enum", "enum_map": {"1:1": "square_hd"}}, "5:4")

    def test_params_override_last(self):
        args = build_args({"size": "aspect", "params": {"resolution": "2K"}, "batch": True},
                          "p", 2, "1:1", [], {"resolution": "4K"})
        self.assertEqual(args, {"prompt": "p", "aspect_ratio": "1:1", "resolution": "4K", "num_images": 2})


class TestPlan(unittest.TestCase):
    def test_batch_vs_single_requests(self):
        jobs, meta = plan({"prompt": "x", "models": ["nano-banana-2.1", "flux-3"], "n": 3}, HERE)
        by_model = {}
        for j in jobs:
            by_model.setdefault(j["model"], []).append((j["index"], j["count"]))
        self.assertEqual(by_model["nano-banana-2.1"], [(1, 3)])          # one request, num_images=3
        self.assertEqual(by_model["flux-3"], [(1, 1), (2, 1), (3, 1)])   # three requests
        self.assertEqual(meta["mode"], "generate")

    def test_batches_are_split_at_the_endpoint_limit(self):
        jobs, _ = plan({"prompt": "x", "models": ["nano-banana-2.1"], "n": 9}, HERE)  # max_batch 4
        self.assertEqual([(j["index"], j["count"]) for j in jobs], [(1, 4), (5, 4), (9, 1)])
        self.assertEqual([j["args"].get("num_images") for j in jobs], [4, 4, None])
        self.assertAlmostEqual(sum(j["price"] for j in jobs), 9 * 0.059)
        defs = {"m": {"generate": {"endpoint": "v/m", "price": 0.01, "batch": True}}}
        jobs, _ = plan({"prompt": "x", "models": ["m"], "n": 5, "model_defs": defs}, HERE)
        self.assertEqual([j["count"] for j in jobs], [4, 1])  # assumed cap without max_batch

    def test_builtin_batch_models_declare_their_limit(self):
        from falg.plan import load_registry
        for name, spec in load_registry().items():
            for mode, s in spec.items():
                if isinstance(s, dict) and s.get("batch"):
                    with self.subTest(model=name, mode=mode):
                        self.assertIsInstance(s.get("max_batch"), int)

    def test_estimate_follows_num_images_override(self):
        jobs, _ = plan({"prompt": "x", "models": ["nano-banana-2.1"],
                        "params": {"*": {"num_images": 4}}}, HERE)
        self.assertEqual(jobs[0]["count"], 4)
        self.assertAlmostEqual(jobs[0]["price"], 4 * 0.059)

    def test_fixed_seed_differs_per_request_when_n_is_split(self):
        jobs, _ = plan({"prompt": "x", "models": ["flux-3"], "n": 3, "params": {"*": {"seed": 7}}}, HERE)
        self.assertEqual([j["args"]["seed"] for j in jobs], [7, 8, 9])
        jobs, _ = plan({"prompt": "x", "models": ["nano-banana-2.1"], "n": 8,
                        "params": {"*": {"seed": 7}}}, HERE)  # two requests of 4
        self.assertEqual([j["args"]["seed"] for j in jobs], [7, 11])
        jobs, _ = plan({"prompt": "x", "models": ["nano-banana-2.1"], "n": 3,
                        "params": {"*": {"seed": 7}}}, HERE)  # one request: seed as given
        self.assertEqual([j["args"]["seed"] for j in jobs], [7])

    def test_seed_given_as_text_is_offset_too(self):  # -p seed=7 sends the string "7"
        jobs, _ = plan({"prompt": "x", "models": ["flux-3"], "n": 3, "params": {"*": {"seed": "7"}}}, HERE)
        self.assertEqual([j["args"]["seed"] for j in jobs], [7, 8, 9])

    def test_null_in_config_params_removes_the_key(self):
        jobs, _ = plan({"prompt": "x", "models": ["flux-3"],
                        "params": {"flux-3": {"output_format": None}}}, HERE)
        self.assertNotIn("output_format", jobs[0]["args"])

    def test_model_without_price_is_unknown_not_free(self):
        defs = {"m": {"generate": {"endpoint": "v/m"}}}
        jobs, _ = plan({"prompt": "x", "models": ["m"], "model_defs": defs}, HERE)
        self.assertIsNone(jobs[0]["price"])

    def test_model_defs_params_merge_with_builtins(self):
        defs = {"flux-3": {"generate": {"params": {"seed": 7, "output_format": None}}}}
        jobs, _ = plan({"prompt": "x", "models": ["flux-3"], "model_defs": defs}, HERE)
        args = jobs[0]["args"]
        self.assertEqual((args["seed"], args["resolution"]), (7, "2k"))
        self.assertNotIn("output_format", args)  # null removes a built-in param

    def test_px_edit_with_auto_aspect_follows_the_source(self):
        png = (b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + (300).to_bytes(4, "big")
               + (200).to_bytes(4, "big") + b"\0" * 8)  # just the header falg reads
        defs = {"m": {"edit": {"endpoint": "v/m", "price": 0.01, "size": "px", "pixels": 1048576}}}
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "photo.png").write_bytes(png)
            jobs, _ = plan({"prompt": "x", "models": ["m"], "model_defs": defs,
                            "images": ["photo.png"]}, Path(d))
            size = jobs[0]["args"]["image_size"]
            self.assertAlmostEqual(size["width"] / size["height"], 1.5, delta=0.05)
            jobs, _ = plan({"prompt": "x", "models": ["m"], "model_defs": defs,
                            "images": ["https://x/a.png"]}, Path(d))
            self.assertNotIn("image_size", jobs[0]["args"])  # unknown: the endpoint decides

    def test_models_string_is_rejected_not_split_into_characters(self):
        with self.assertRaisesRegex(ValueError, "models must be a list"):
            plan({"prompt": "x", "models": "flux-3"}, HERE)

    def test_underscore_notes_are_never_prompts_or_options(self):
        cfg = {"template": "{prompt} {style}",
               "prompts": {"_note": "try owls", "fox": "a fox"},
               "vars": {"style": {"_todo": "chalk?", "riso": "Riso."}, "_axis": {"a": "x", "b": "y"}},
               "params": {"_why": {"seed": 1}, "_version": 2, "*": {"_note": "keep png", "seed": 3}}}
        jobs, _ = plan({**cfg, "models": ["flux-3"]}, HERE)
        self.assertEqual([j["prompt"] for j in jobs], ["a fox Riso."])
        self.assertEqual(jobs[0]["args"]["seed"], 3)
        self.assertNotIn("_note", jobs[0]["args"])  # notes are never sent to fal

    def test_ideogram_sizes_are_from_its_accepted_list(self):
        from falg.plan import load_registry
        spec = load_registry()["ideogram-4.5"]["generate"]
        for aspect in ("1:1", "3:2", "2:3", "4:3", "3:4", "16:9", "9:16"):
            with self.subTest(aspect=aspect):
                size = size_args(spec, aspect)["image_size"]
                w, h = (int(x) for x in aspect.split(":"))
                self.assertAlmostEqual(size["width"] / size["height"], w / h, delta=0.02)
        with self.assertRaises(ValueError):  # not on the list: an error before anything is sent
            size_args(spec, "21:9")

    def test_misspelled_params_scope_is_rejected(self):
        with self.assertRaises(ValueError):
            plan({"prompt": "x", "models": ["flux-3"], "params": {"flux3": {"seed": 7}}}, HERE)
        # a registry model not in this run is fine (configs run with -m subsets)
        plan({"prompt": "x", "models": ["flux-3"], "params": {"nano-banana-2.1": {"seed": 7}}}, HERE)

    def test_bad_aspect_is_a_value_error(self):
        for bad in ("1:0", "0:1", "x:2", "-3:2"):
            with self.subTest(aspect=bad), self.assertRaises(ValueError):
                plan({"prompt": "x", "models": ["gpt-image-2.5"]}, HERE, aspect=bad)

    def test_invalid_counts_are_rejected(self):
        for bad in ({"n": 0}, {"n": -1}, {"n": "2"}, {"n": True},
                    {"params": {"*": {"num_images": 0}}}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                plan({"prompt": "x", "models": ["nano-banana-2.1"], **bad}, HERE)

    def test_unknown_model_and_missing_mode(self):
        with self.assertRaises(ValueError):
            plan({"prompt": "x", "models": ["nope"]}, HERE)
        with self.assertRaises(ValueError):  # recraft-vector has no edit endpoint
            plan({"prompt": "x", "models": ["recraft-vector"], "images": ["https://x/y.png"]}, HERE)

    def test_duplicate_and_unsafe_model_names_are_rejected(self):
        with self.assertRaises(ValueError):
            plan({"prompt": "x", "models": ["flux-3", "flux-3"]}, HERE)
        defs = {"vendor/model": {"generate": {"endpoint": "vendor/model", "price": 0.01}}}
        with self.assertRaises(ValueError):
            plan({"prompt": "x", "models": ["vendor/model"], "model_defs": defs}, HERE)

    def test_model_names_differing_only_in_case_are_rejected(self):
        defs = {"Flux-3": {"generate": {"endpoint": "v/m", "price": 0.01}}}
        with self.assertRaises(ValueError):
            plan({"prompt": "x", "models": ["flux-3", "Flux-3"], "model_defs": defs}, HERE)

    def test_prompt_override_in_params_is_rejected(self):
        for scope in ("*", "flux-3"):
            with self.subTest(scope=scope), self.assertRaises(ValueError):
                plan({"prompt": "x", "models": ["flux-3"], "params": {scope: {"prompt": "other"}}}, HERE)
        defs = {"flux-3": {"generate": {"params": {"prompt": "cat"}}}}  # registry/model_defs too
        with self.assertRaises(ValueError):
            plan({"prompt": "x", "models": ["flux-3"], "model_defs": defs}, HERE)

    def test_images_switch_to_edit_endpoints(self):
        jobs, meta = plan({"prompt": "x", "models": ["nano-banana-2.1"],
                           "images": ["https://example.com/a.png"]}, HERE)
        self.assertEqual(meta["mode"], "edit")
        self.assertEqual(jobs[0]["endpoint"], "google/nano-banana-2.1/edit")
        self.assertEqual(jobs[0]["args"]["image_urls"], ["https://example.com/a.png"])
        self.assertEqual(jobs[0]["args"]["aspect_ratio"], "auto")

    def test_image_paths(self):
        with tempfile.TemporaryDirectory() as home, mock.patch.dict(os.environ, {"HOME": home}):
            (Path(home) / "pic.png").write_bytes(b"png")
            jobs, _ = plan({"prompt": "x", "models": ["flux-3"], "images": ["~/pic.png"]}, HERE)
            self.assertEqual(jobs[0]["sources"], [str((Path(home) / "pic.png").resolve())])
            for bad in (["~/missing.png"], "~/pic.png"):  # missing file; a string, not a list
                with self.subTest(images=bad), self.assertRaises(ValueError):
                    plan({"prompt": "x", "models": ["flux-3"], "images": bad}, HERE)

    def test_examples_plan(self):
        for cfg_file in sorted((HERE.parent / "examples").glob("*.json")):
            import json
            cfg = json.loads(cfg_file.read_text())
            if cfg.get("images"):
                continue  # placeholder paths
            with self.subTest(cfg_file.name):
                jobs, _ = plan(cfg, cfg_file.parent)
                self.assertTrue(jobs)
                self.assertFalse(any(j["unresolved"] for j in jobs))


def _info(props, required=(), name="Input"):
    """An input schema as fal.input_schema returns it."""
    image_size = {"properties": {"width": {"type": "integer"}, "height": {"type": "integer"}}}
    return {"name": name, "schema": {"properties": {"prompt": {"type": "string"}, **props},
                                     "required": ["prompt", *required]},
            "all": {"ImageSize": image_size}}


SEEDREAM = {  # the shape of bytedance/seedream/v5.5/text-to-image
    "image_size": {"anyOf": [{"$ref": "#/components/schemas/ImageSize"},
                             {"enum": ["square_hd", "landscape_16_9", "auto_2K"], "type": "string"}],
                   "description": "Total pixels must be between 921600 and 4624220, with aspect "
                                  "ratio between 1/16 and 16."},
    "output_format": {"enum": ["jpeg", "png"]},
    "num_images": {"minimum": 1, "maximum": 6, "type": "integer"},
}
NANO = {  # the shape of google/nano-banana-2.1
    "aspect_ratio": {"anyOf": [{"type": "string", "enum": ["auto", "16:9", "3:2", "1:1"]},
                               {"type": "null"}]},
    "resolution": {"enum": ["1K", "2K", "4K"]},
    "num_images": {"maximum": 4, "minimum": 1, "type": "integer"},
}
URLS = {"image_urls": {"items": {"type": "string"}, "type": "array"}}


def fake_schemas(table):
    def input_schema(ep):
        if ep not in table:
            raise fal.FalError(f"HTTP 404 from openapi: {ep}")
        return table[ep]
    return input_schema


class TestEndpoints(unittest.TestCase):
    def setUp(self):
        for p in (mock.patch.object(fal, "find_key", lambda dirs=(): "key"),
                  mock.patch.object(fal, "prices", lambda eps, key: {}),
                  mock.patch.object(fal, "input_schema",
                                    side_effect=AssertionError("unexpected network call"))):
            p.start()
            self.addCleanup(p.stop)

    def schemas(self, table):
        p = mock.patch.object(fal, "input_schema", side_effect=fake_schemas(table))
        p.start()
        self.addCleanup(p.stop)

    def test_names_come_from_the_endpoint(self):
        from falg.endpoint import derive_name
        cases = {"bytedance/seedream/v5.5/text-to-image": "seedream-v5.5",
                 "bytedance/seedream/v5.5/edit": "seedream-v5.5",
                 "openai/gpt-image-2.6/flare/text-to-image": "gpt-image-2.6-flare",
                 "ideogram/v4.5": "ideogram-v4.5",  # a version alone keeps the vendor
                 "fal-ai/flux-pro/kontext": "flux-pro-kontext",  # fal-ai/<model>: no vendor to drop
                 "fal-ai/bytedance/seedream/v4.5/text-to-image": "bytedance-seedream-v4.5"}
        for ep, name in cases.items():
            with self.subTest(ep=ep):
                self.assertEqual(derive_name(ep, {}), name)
        # a registry name is never reused for another endpoint
        self.assertEqual(derive_name("acme/flux-3/text-to-image", {"flux-3": {}}), "acme-flux-3")

    def test_specs_from_schemas(self):
        from falg.endpoint import spec_from_schema
        s = spec_from_schema("v/s", _info(SEEDREAM), "generate")
        self.assertEqual((s["size"], s["pixels"], s["max_batch"]), ("px", 4624220, 6))
        self.assertEqual(s["params"], {"output_format": "png", "num_images": 1})
        wh = size_args(s, "16:9")["image_size"]
        self.assertLessEqual(wh["width"] * wh["height"], 4624220)

        s = spec_from_schema("v/n", _info(NANO), "generate")
        self.assertEqual((s["size"], s["params"]), ("aspect", {"resolution": "2K", "num_images": 1}))
        with self.assertRaisesRegex(ValueError, "not available"):  # before anything is sent
            size_args(s, "21:9")

        presets = {"image_size": {"enum": ["square_hd", "landscape_16_9", "auto"]}}
        s = spec_from_schema("v/p", _info({**presets, **URLS}), "edit")
        self.assertEqual(s["enum_map"], {"1:1": "square_hd", "16:9": "landscape_16_9", "auto": "auto"})
        self.assertEqual(size_args(s, "auto"), {"image_size": "auto"})
        from falg.endpoint import _max_pixels
        self.assertIsNone(_max_pixels("Image size in pixels, each side between 256 and 1440."))
        self.assertIsNone(_max_pixels("Total megapixels must be between 1 and 4."))

        one = {"image_url": {"type": "string"}}
        s = spec_from_schema("v/one", _info(one, ["image_url"]), "edit")
        args = build_args(s, "p", 1, None, ["https://x/a.png"], {})
        self.assertEqual(args["image_url"], "https://x/a.png")  # a string, not a list
        with self.assertRaisesRegex(ValueError, "one input image"):
            build_args(s, "p", 1, None, ["https://x/a.png", "https://x/b.png"], {})
        with self.assertRaisesRegex(ValueError, "needs input images"):
            spec_from_schema("v/one", _info(one, ["image_url"]), "generate")
        with self.assertRaisesRegex(ValueError, "takes no input images"):
            spec_from_schema("v/s", _info(SEEDREAM), "edit")

    def test_an_endpoint_works_as_a_model(self):
        ep = "bytedance/seedream/v5.5/text-to-image"
        self.schemas({ep: _info(SEEDREAM)})
        with mock.patch.object(fal, "prices", lambda eps, key: {
                ep: {"endpoint_id": ep, "unit_price": 0.03, "unit": "images"}}):
            jobs, meta = plan({"prompt": "x", "models": [ep], "n": 8, "aspect": "16:9",
                               "params": {ep: {"seed": 3}}}, HERE)
        self.assertEqual({j["model"] for j in jobs}, {"seedream-v5.5"})
        self.assertEqual([j["count"] for j in jobs], [6, 2])
        self.assertEqual((jobs[0]["endpoint"], jobs[0]["args"]["seed"]), (ep, 3))
        self.assertAlmostEqual(sum(j["price"] for j in jobs), 8 * 0.03)
        self.assertEqual(meta["models"], ["seedream-v5.5"])
        self.assertEqual(meta["derived"]["seedream-v5.5"]["from"], ep)
        jobs, _ = plan({"prompt": "x", "models": [ep]}, HERE)
        self.assertEqual(jobs[0]["args"]["num_images"], 1)  # sent even for one image

    def test_generic_units_leave_the_price_unknown(self):
        ep = "v/m/text-to-image"
        self.schemas({ep: _info(SEEDREAM)})
        with mock.patch.object(fal, "prices", lambda eps, key: {
                ep: {"endpoint_id": ep, "unit_price": 0.03, "unit": "units"}}):
            jobs, _ = plan({"prompt": "x", "models": [ep]}, HERE)
        self.assertIsNone(jobs[0]["price"])
        self.assertIn("$0.03 / units", jobs[0]["price_note"])
        with mock.patch.object(fal, "prices", lambda eps, key: {
                ep: {"endpoint_id": ep, "unit_price": 0.01, "unit": "megapixels"}}):
            jobs, _ = plan({"prompt": "x", "models": [ep]}, HERE)
        self.assertIsNone(jobs[0]["price"])  # no per-megapixel modelling (AGENTS.md)

    def test_edits_use_the_edit_endpoint_next_to_it(self):
        t2i = "v/m/text-to-image"
        self.schemas({t2i: _info(SEEDREAM), "v/m/edit-image": _info({**SEEDREAM, **URLS})})
        jobs, meta = plan({"prompt": "x", "models": [t2i], "images": ["https://x/a.png"]}, HERE)
        self.assertEqual((meta["mode"], jobs[0]["endpoint"]), ("edit", "v/m/edit-image"))
        self.assertEqual(jobs[0]["args"]["image_urls"], ["https://x/a.png"])
        self.assertNotIn("image_size", jobs[0]["args"])  # aspect auto + a URL: the endpoint decides
        with self.assertRaisesRegex(ValueError, "more than once"):
            plan({"prompt": "x", "models": [t2i, t2i], "images": ["https://x/a.png"]}, HERE)
        self.schemas({t2i: _info(SEEDREAM)})
        with self.assertRaisesRegex(ValueError, "no edit endpoint was found"):
            plan({"prompt": "x", "models": [t2i], "images": ["https://x/a.png"]}, HERE)

    def test_edit_candidates_follow_catalogued_shapes(self):
        from falg.endpoint import edit_candidates
        self.assertIn("ideogram/v4/image-to-image", edit_candidates("ideogram/v4"))
        self.assertIn("blackforestlabs/flux-3/klein/edit-image/lora",
                      edit_candidates("blackforestlabs/flux-3/klein/text-to-image/lora"))
        self.assertEqual(edit_candidates("v/m/edit"), [])

    def test_registry_endpoints_use_the_registry_entry(self):
        jobs, meta = plan({"prompt": "x", "models": ["google/nano-banana-2.1"],
                           "images": ["https://x/a.png"]}, HERE)  # no schema read (no network)
        self.assertEqual((jobs[0]["model"], jobs[0]["endpoint"]),
                         ("nano-banana-2.1", "google/nano-banana-2.1/edit"))
        self.assertNotIn("derived", meta)
        scoped = {"blackforestlabs/flux-3/text-to-image": {"seed": 5},  # endpoint scopes,
                  "blackforestlabs/flux-3/edit-image": {"seed": 6}}     # registry name
        jobs, _ = plan({"prompt": "x", "models": ["flux-3"], "params": scoped}, HERE)
        self.assertEqual(jobs[0]["args"]["seed"], 5)  # only this mode's endpoint
        jobs, _ = plan({"prompt": "x", "models": ["flux-3"], "params": scoped,
                        "images": ["https://x/a.png"]}, HERE)
        self.assertEqual(jobs[0]["args"]["seed"], 6)
        with self.assertRaisesRegex(ValueError, "unknown model"):  # a typo in an endpoint scope
            plan({"prompt": "x", "models": ["flux-3"],
                  "params": {"blackforestlabs/flux-3/text-to-imag": {"seed": 5}}}, HERE)
        # an edit endpoint never silently stands in for generation: its own schema decides
        self.schemas({"google/nano-banana-2.1/edit": _info({**NANO, **URLS}, ["image_urls"])})
        with self.assertRaisesRegex(ValueError, "needs input images"):
            plan({"prompt": "x", "models": ["google/nano-banana-2.1/edit"]}, HERE)
        with self.assertRaises(ValueError):  # the same model twice
            plan({"prompt": "x", "models": ["flux-3", "blackforestlabs/flux-3/text-to-image"]}, HERE)

    def test_cheap_checks_run_before_any_schema_is_read(self):
        with self.assertRaisesRegex(ValueError, "aspect"):
            plan({"prompt": "x", "models": ["v/m"]}, HERE, aspect="x:2")

    def test_unknown_endpoint_is_a_value_error(self):
        self.schemas({})
        with self.assertRaisesRegex(ValueError, "falg search"):
            plan({"prompt": "x", "models": ["nobody/nothing"]}, HERE)


if __name__ == "__main__":
    unittest.main()
