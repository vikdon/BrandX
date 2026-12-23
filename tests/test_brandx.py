"""Conformance cases for the 1.0 wire format. Run with unittest discover."""

import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import warnings
import zipfile

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from assets import check_asset
from brandx import run, source, validate
from extensions import DEPENDENCIES
from packaging_opc import CONTENT_TYPES, ROOT_RELS, read_package, write_package
from tokens import TYPES, check_tokens


def encode(obj):
    return (json.dumps(obj, indent=2) + "\n").encode()


def package(parts, types):
    output = io.BytesIO()
    write_package(output, parts, types)
    return output


def unknown(required=False):
    parts, types = source(ROOT / "examples/minimal")
    manifest = json.loads(parts["manifest.json"])
    path = "extensions/future.json"
    manifest["extensions"].append({"id": "future", "version": "2.0",
                                   "dependencies": [], "required": required})
    types[path] = "application/json"
    manifest["parts"].append({"path": path, "mediaType": types[path]})
    parts["manifest.json"] = encode(manifest)
    parts[path] = b'{ "id":"future", "version":"2.0", "custom": [1, 2, 3] }\n'
    return parts, types


def zip_variant(items, compression=zipfile.ZIP_STORED):
    result = io.BytesIO()
    with zipfile.ZipFile(result, "w", compression=compression) as z:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            for path, data in items:
                z.writestr(path, data)
    return result


class ReferenceKits(unittest.TestCase):
    def test_schemas(self):
        for path in (ROOT / "schemas").glob("*.schema.json"):
            Draft202012Validator.check_schema(json.loads(path.read_bytes()))

    def test_minimal(self):
        parts, types = source(ROOT / "examples/minimal")
        self.assertEqual(len(parts), 2)
        self.assertEqual(validate(*read_package(package(parts, types))), [])

    def test_studio(self):
        parts, types = source(ROOT / "examples/studio")
        reference = ROOT / "examples/studio.brandx"
        self.assertEqual(package(parts, types).getvalue(), reference.read_bytes())
        self.assertEqual(validate(*read_package(reference)), [])
        self.assertEqual({Path(p).stem for p in parts if p.startswith("extensions/")},
                         set(DEPENDENCIES))
        tokens = check_tokens({n: json.loads(v) for n, v in parts.items() if n.startswith("tokens/")})
        self.assertEqual(set(tokens.values()), TYPES)

    def test_required_catalog_module(self):
        parts, types = source(ROOT / "examples/studio", ["ai-video"])
        self.assertEqual(validate(parts, types), [])
        with self.assertRaises(ValueError):
            source(ROOT / "examples/minimal", ["motion"])

    def test_asset_subdirectory_round_trip(self):
        parts, types = source(ROOT / "examples/studio")
        old, new = "assets/mark.svg", "assets/sub.rels/mark.svg"
        parts[new] = parts.pop(old)
        types[new] = types.pop(old)
        for key in ("core.json", "manifest.json"):
            parts[key] = parts[key].replace(old.encode(), new.encode())
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            target, folder = Path(tmp) / "kit.brandx", Path(tmp) / "kit"
            write_package(target, parts, types)
            self.assertEqual(run(["unpack", str(target), str(folder)]), 0)
            self.assertEqual(source(folder), (parts, types))

    def test_unsupported_required_fixture(self):
        path = ROOT / "tests/unsupported-required.brandx"
        self.assertEqual(package(*unknown(True)).getvalue(), path.read_bytes())
        with self.assertRaisesRegex(ValueError, "Unsupported required"):
            validate(*read_package(path))

    def test_optional_extension_round_trip(self):
        parts, types = unknown()
        self.assertEqual(validate(parts, types), ["future"])
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            root = Path(tmp)
            first, next_file, last = (str(root / name) for name in ("a.brandx", "b.brandx", "c.brandx"))
            folder = str(root / "payloads")
            write_package(first, parts, types)
            self.assertEqual(run(["repack", first, next_file]), 0)
            self.assertEqual(run(["unpack", next_file, folder]), 0)
            self.assertEqual(run(["pack", folder, last]), 0)
            self.assertEqual(read_package(last), (parts, types))
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(run(["repack", first, last]), 1)
            self.assertEqual(read_package(last), (parts, types))

    def test_unsupported_dependency(self):
        parts, types = source(ROOT / "examples/studio")
        doc = json.loads(parts["manifest.json"])
        for entry in doc["extensions"]:
            if entry["id"] == "audio":
                entry["version"] = "2.0"
        parts["extensions/audio.json"] = b'{"id":"audio","version":"2.0"}'
        parts["manifest.json"] = encode(doc)
        self.assertEqual(validate(parts, types), ["ai-video", "audio"])
        for entry in doc["extensions"]:
            if entry["id"] == "ai-video":
                entry["required"] = True
        parts["manifest.json"] = encode(doc)
        with self.assertRaisesRegex(ValueError, "Unsupported required"):
            validate(parts, types)

    def test_dependencies(self):
        for deps in (["future"], ["missing"], ["future", "future"]):
            with self.subTest(deps=deps), self.assertRaises(ValueError):
                parts, types = unknown()
                doc = json.loads(parts["manifest.json"])
                doc["extensions"][0]["dependencies"] = deps
                parts["manifest.json"] = encode(doc)
                validate(parts, types)


class InvalidPayloads(unittest.TestCase):
    def setUp(self):
        self.parts, self.types = source(ROOT / "examples/studio")

    def reject(self, name, mutate):
        doc = json.loads(self.parts[name])
        mutate(doc)
        with self.assertRaises(ValueError):
            validate({**self.parts, name: encode(doc)}, self.types)

    def test_manifest(self):
        for change in (
            lambda m: m.update(formatVersion="1.1"),
            lambda m: m["parts"].pop(),
            lambda m: m["parts"].append(m["parts"][0]),
            lambda m: m["parts"][0].update(mediaType="text/plain"),
            lambda m: m["extensions"][0].update(version="1.1"),
            lambda m: m["extensions"].pop(),
            lambda m: m["extensions"].append(m["extensions"][0]),
            lambda m: next(e for e in m["extensions"] if e["id"] == "ai-video").update(dependencies=[]),
        ):
            self.reject("manifest.json", change)

    def test_core(self):
        for change in (
            lambda d: d["metadata"].update(modified="2026-02-29"),
            lambda d: d["brand"].update(id="fold\n"),
            lambda d: d["assets"][0].pop("rights"),
            lambda d: d["logos"][0].update(asset="missing"),
            lambda d: d["colors"].append(d["colors"][0]),
            lambda d: d["fonts"][0].update(asset="mark"),
            lambda d: d["colors"][0].update(token="tokens/brand.tokens.json#type.weight"),
        ):
            self.reject("core.json", change)

    def test_strict_json(self):
        parts, types = unknown()
        name = "extensions/future.json"
        for value in (b"NaN", b"1e5000", b"9007199254740992", b'"\\uD800"', b'1,"custom":2',
                      b'"\xff"', b"[" * 65 + b"]" * 65):
            parts[name] = b'{"id":"future","version":"2.0","custom":' + value + b"}"
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate(parts, types)

    def test_tokens(self):
        for change in (
            lambda d: d["palette"]["ink"].update({"$value": "{semantic.foreground}"}),
            lambda d: d["type"]["title"]["$value"].update(fontSize="{motion.fast}"),
            lambda d: d["motion"]["ease"].update({"$value": [-1, 0, 1, 1]}),
            lambda d: d["semantic"]["foreground"].update({"$value": "{missing}"}),
            lambda d: d["brand"]["shadow"]["$value"]["color"]["components"][0].update(
                {"$ref": "#/palette/ink/$value/components/9"}),
        ):
            self.reject("tokens/brand.tokens.json", change)

    def test_rules_and_media(self):
        for key, change in (
            ("audio", lambda d: d["rules"].append(d["rules"][0])),
            ("guidelines", lambda d: d["rules"][0].pop("source")),
            ("motion", lambda d: d["animations"][0]["keyframes"][1].update(at=0)),
            ("video", lambda d: d["profiles"][0]["safeArea"].update(top=0.95)),
            ("video", lambda d: d["effects"][0]["parameters"][0].update(value=99)),
            ("ai-video", lambda d: d["motion"][0].update(animation="missing")),
            ("ai-video", lambda d: d["brief"].update(callToAction="verbal-identity#absent")),
            ("ai-video", lambda d: d["brief"].update(maxFrames=1)),
            ("brand-compliance", lambda d: d["rules"][0]["check"].update(value=1)),
        ):
            with self.subTest(module=key):
                self.reject(f"extensions/{key}.json", change)

    def test_asset_checks(self):
        name = "assets/mark.svg"
        for invalid in (b"not an SVG", self.parts[name].replace(b"<path", b'<path onclick="x"'),
                        self.parts[name].replace(b"<path", b"<script/> <path")):
            with self.assertRaises(ValueError):
                validate({**self.parts, name: invalid}, self.types)
        with self.assertRaises(ValueError):
            check_asset("assets/mark.png", self.parts[name])
        check_asset("assets/grade.cube", b"LUT_3D_SIZE 2\n" + b"0 1 0\n" * 8)
        with self.assertRaises(ValueError):
            check_asset("assets/grade.cube", b"LUT_3D_SIZE 2\n0 1 0\n")


class Container(unittest.TestCase):
    def setUp(self):
        self.original = package(*source(ROOT / "examples/minimal"))
        with zipfile.ZipFile(self.original) as archive:
            self.items = {n: archive.read(n) for n in archive.namelist()}

    def test_deflate(self):
        data = zip_variant(self.items.items(), zipfile.ZIP_DEFLATED)
        self.assertEqual(validate(*read_package(data)), [])

    def test_illegal_entries(self):
        for name in ("core.json", "CORE.JSON", "/root", "../core.json", "assets/NUL.png",
                     "assets\\logo.png", "assets/%2e%2e/a", "assets//image.png"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                read_package(zip_variant([*self.items.items(), (name, b"extra")]))

    def test_opc_relationships(self):
        for source_xml, replacement in (
            (b'Target="', b'TargetMode="External" Target="'),
            (b"manifest.json", b"wrong.json"),
            (b"<Relationships ", b"<!DOCTYPE Relationships><Relationships "),
            (b"urn:uuid:", b"urn:other:"),
        ):
            items = dict(self.items)
            items[ROOT_RELS] = items[ROOT_RELS].replace(source_xml, replacement)
            with self.assertRaises(ValueError):
                read_package(zip_variant(items.items()))

    def test_content_types(self):
        self.items[CONTENT_TYPES] = self.items[CONTENT_TYPES].replace(b"application/json", b"text/html")
        with self.assertRaises(ValueError):
            read_package(zip_variant(self.items.items()))

    def test_compression_limit(self):
        self.items["core.json"] += b" " * 200_000
        with self.assertRaises(ValueError):
            read_package(zip_variant(self.items.items(), zipfile.ZIP_DEFLATED))

    def test_corruption(self):
        data = self.original.getvalue()
        for bad in (data[:-1], data + b"x", data.replace(b"Fold Studio", b"Bold Studio"),
                    data.replace(b"core.json", b"core.jsoN", 1)):
            with self.assertRaises(ValueError):
                read_package(io.BytesIO(bad))


if __name__ == "__main__":
    unittest.main()
