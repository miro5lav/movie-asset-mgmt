"""Tests for the local film-studio MAM.  Run: python -m unittest -v test_mam"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

from PIL import Image

from mam import AssetManager

# If you move this file into a tests/ subdirectory, change to parents[1].
MAM_PY = Path(__file__).resolve().with_name("mam.py")


class AssetManagerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.manager = AssetManager(self.root, confirm_defaults=True)

    # ----------------------------------------------------------------- helpers

    def make_wav(self, name: str, frames: int = 800) -> Path:
        path = self.root / name
        with wave.open(str(path), "wb") as file:
            file.setnchannels(1)
            file.setsampwidth(2)
            file.setframerate(8000)
            file.writeframes(b"\x00\x00" * frames)
        return path

    def audit_events(self) -> list[dict]:
        path = self.root / "audit" / "audit.jsonl"
        if not path.is_file():
            return []
        return [
            json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]

    def event_names(self) -> list[str]:
        return [event["event"] for event in self.audit_events()]

    def versions(self, record: dict) -> list[str]:
        return [entry["version"] for entry in record["version_history"]]

    def command(self, *args: str) -> list[str]:
        return [sys.executable, str(MAM_PY), "--root", str(self.root), *args]

    def run_cli(self, *args: str) -> dict | list:
        completed = subprocess.run(
            self.command(*args), check=True, capture_output=True, text=True
        )
        return json.loads(completed.stdout)

    # ------------------------------------------------------------------- ingest

    def test_ingest_version_and_lineage_preserves_files(self):
        original = self.make_wav("first.wav")
        first = self.manager.ingest(original, project="MovieA", scene="Scene001")
        asset_id = first["asset_id"]

        second = self.manager.ingest(self.make_wav("revision.wav"), asset_id=asset_id)

        self.assertEqual(second["version"], "v002")
        self.assertEqual(second["created_at"], first["created_at"])
        self.assertEqual(self.versions(second), ["v001", "v002"])
        self.assertTrue((self.root / first["version_history"][0]["path"]).exists())
        self.assertTrue((self.root / second["version_history"][1]["path"]).exists())
        self.assertEqual(second["lineage"]["edges"], [{"from": "v001", "to": "v002"}])
        self.assertEqual(self.manager.find_by_scene("Scene001")[0]["asset_id"], asset_id)

        self.assertTrue((self.root / "notifications").is_dir())
        names = self.event_names()
        for expected in ("UPLOAD", "EXTRACTION", "DUPLICATE CHECK",
                         "VERSION CREATED", "INGEST"):
            self.assertIn(expected, names)

        lineage = self.manager.add_lineage_stage(asset_id, "Proxy", "v002")
        self.assertEqual(
            [node["node_id"] for node in lineage["nodes"]], ["v001", "v002", "Proxy"]
        )
        self.assertEqual(lineage["edges"][-1], {"from": "v002", "to": "Proxy"})

    def test_exact_duplicate_and_invalid_version_request(self):
        self.manager.ingest(self.make_wav("first.wav"), asset_id="AST-12345")
        self.manager.ingest(self.make_wav("second.wav"), asset_id="AST-12345")

        self.assertEqual({entry["type"] for entry in self.manager.find_duplicates()}, {"exact"})

        with self.assertRaises(ValueError):
            self.manager.delete_version("AST-12345", "v999")

    def test_exact_hash_in_same_context_creates_next_version(self):
        source = self.make_wav("car-horn.wav")
        first = self.manager.ingest(
            source, project="MovieA", sequence="Seq001", scene="Scene001"
        )
        renamed = self.root / "renamed-car-horn.wav"
        renamed.write_bytes(source.read_bytes())
        second = self.manager.ingest(
            renamed, project="MovieA", sequence="Seq001", scene="Scene001"
        )

        self.assertEqual(second["asset_id"], first["asset_id"])
        self.assertEqual(second["version"], "v002")
        self.assertEqual(len(second["version_history"]), 2)
        self.assertEqual(second["version_history"][-1]["source_filename"], "renamed-car-horn.wav")

    def test_exact_hash_in_different_shot_creates_new_asset(self):
        source = self.make_wav("car-horn.wav")
        first = self.manager.ingest(source, project="MovieA", shot="Shot001")
        renamed = self.root / "other-shot.wav"
        renamed.write_bytes(source.read_bytes())
        second = self.manager.ingest(renamed, project="MovieA", shot="Shot002")

        self.assertNotEqual(second["asset_id"], first["asset_id"])
        self.assertEqual(second["version"], "v001")

    def test_image_metadata_and_failed_ingest_restores_incoming(self):
        source = self.root / "picture.png"
        Image.new("RGB", (16, 16), "red").save(source)
        record = self.manager.ingest(source)

        self.assertEqual(record["asset_type"], "Images")
        self.assertEqual(record["metadata"]["width"], 16)
        self.assertEqual(record["metadata"]["height"], 16)

        invalid = self.root / "incoming" / "invalid.png"
        invalid.parent.mkdir(parents=True, exist_ok=True)
        invalid.write_bytes(b"not an image")
        with self.assertRaises(OSError):
            self.manager.ingest(invalid)
        self.assertTrue(invalid.exists())

    def test_upload_same_name_as_pending_file_preserves_both(self):
        source = self.make_wav("noise.wav")
        pending = self.root / "incoming" / "noise.wav"
        pending.parent.mkdir(parents=True, exist_ok=True)
        pending.write_bytes(b"pending upload")

        first = self.manager.ingest(self.make_wav("first.wav"))
        record = self.manager.ingest(source, asset_id=first["asset_id"])

        self.assertEqual(record["version"], "v002")
        self.assertEqual(record["metadata"]["filename"], "noise.wav")
        self.assertEqual(pending.read_bytes(), b"pending upload")
        self.assertTrue(source.exists())
        self.assertEqual(self.manager.uploads.pending(), [pending])

    def test_invalid_asset_id_does_not_stage_file(self):
        source = self.make_wav("invalid-id.wav")
        for asset_id in ("AST-", "AST-../outside", "AST-hello:world"):
            with self.assertRaises(ValueError):
                self.manager.ingest(source, asset_id=asset_id)
        self.assertFalse((self.root / "incoming").exists())

    # ------------------------------------------------------------------- delete

    def test_delete_duplicate_version_removes_media_and_stale_matches(self):
        self.manager.ingest(self.make_wav("first.wav"), asset_id="AST-12345")
        second = self.manager.ingest(self.make_wav("second.wav"), asset_id="AST-12345")
        deleted_media = self.root / second["version_history"][-1]["path"]

        deleted = self.manager.delete_version("AST-12345", "v002")

        self.assertEqual(
            deleted, {"asset_id": "AST-12345", "version": "v002", "deleted": True}
        )
        self.assertFalse(deleted_media.exists())
        self.assertEqual(self.versions(self.manager.get("AST-12345")), ["v001"])
        self.assertEqual(self.manager.find_duplicates(), [])

    def test_delete_first_version_keeps_remaining_history(self):
        self.manager.ingest(self.make_wav("first.wav"), asset_id="AST-12345")
        self.manager.ingest(self.make_wav("second.wav"), asset_id="AST-12345")
        record = self.manager.get("AST-12345")
        first_media = self.root / record["version_history"][0]["path"]

        deleted = self.manager.delete_version("AST-12345", "v001")

        self.assertEqual(
            deleted, {"asset_id": "AST-12345", "version": "v001", "deleted": True}
        )
        self.assertFalse(first_media.exists())
        remaining = self.manager.get("AST-12345")
        self.assertEqual(self.versions(remaining), ["v002"])
        self.assertEqual(remaining["version"], "v002")
        self.assertTrue((self.root / remaining["version_history"][0]["path"]).exists())

    def test_delete_middle_and_latest_versions_preserves_remaining_history(self):
        self.manager.ingest(self.make_wav("first.wav"), asset_id="AST-12345")
        self.manager.ingest(self.make_wav("middle.wav"), asset_id="AST-12345")
        self.manager.ingest(self.make_wav("third.wav", frames=1600), asset_id="AST-12345")
        self.manager.add_lineage_stage("AST-12345", "Proxy", "v002")

        self.manager.delete_version("AST-12345", "v002")
        record = self.manager.get("AST-12345")

        self.assertEqual(self.versions(record), ["v001", "v003"])
        self.assertEqual(record["version"], "v003")
        node_ids = [node["node_id"] for node in record["lineage"]["nodes"]]
        self.assertNotIn("v002", node_ids)
        self.assertNotIn("Proxy", node_ids)
        self.assertTrue((self.root / record["version_history"][0]["path"]).exists())
        self.assertTrue((self.root / record["version_history"][1]["path"]).exists())

        self.manager.delete_version("AST-12345", "v003")
        self.assertEqual(self.manager.get("AST-12345")["version"], "v001")
        with self.assertRaises(FileNotFoundError):
            self.manager.delete_version("AST-12345", "v001")

    def test_cli_delete_requires_known_version_and_keeps_media_on_error(self):
        record = self.manager.ingest(self.make_wav("first.wav"), asset_id="AST-12345")

        missing = subprocess.run(
            self.command("delete", "AST-12345", "--version", "v999"),
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(missing.returncode, 0)
        self.assertTrue((self.root / record["version_history"][0]["path"]).exists())

        deleted = self.run_cli("delete", "AST-12345", "--version", "v001")
        self.assertTrue(deleted["deleted"])
        with self.assertRaises(FileNotFoundError):
            self.manager.get("AST-12345")

    def test_cli_delete_missing_asset_is_user_friendly(self):
        missing = subprocess.run(
            self.command("delete", "AST-does-not-exist", "--version", "v001"),
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("'AST-does-not-exist' was not found in the catalog", missing.stderr)

    # ------------------------------------------------------------------ CLI

    def test_cli_upload_and_search(self):
        source = self.make_wav("cli.wav")
        upload = self.run_cli("upload", str(source), "--confirm-defaults")

        self.assertEqual(upload["asset_type"], "Audio")
        self.assertTrue((self.root / upload["version_history"][0]["path"]).is_file())

        results = self.run_cli("search", "--asset-type", "Audio")
        self.assertEqual([record["asset_id"] for record in results], [upload["asset_id"]])
        self.assertEqual(self.run_cli("search", "--project", "Default")[0]["asset_id"], upload["asset_id"])
        self.assertEqual(self.run_cli("search", "--status", "INGESTED")[0]["asset_id"], upload["asset_id"])
        self.assertEqual(self.run_cli("assets"), [upload])

    def test_cli_user_asset_id_creates_and_versions_asset(self):
        source = self.make_wav("custom.wav")

        first = self.run_cli("upload", str(source), "--asset-id", "AST-12345", "--confirm-defaults")
        self.assertEqual(first["asset_id"], "AST-12345")
        self.assertEqual(first["version"], "v001")

        updated = self.run_cli("upload", str(source), "--asset-id", "AST-12345", "--confirm-defaults")
        self.assertEqual(updated["version"], "v002")
        self.assertEqual(self.versions(updated), ["v001", "v002"])

    # ----------------------------------------------------------------- media types

    @unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg is required for this test")
    def test_video_fingerprint_and_near_duplicate(self):
        source = self.root / "sample.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "lavfi", "-i", "color=c=red:size=64x64:rate=8",
                "-f", "lavfi", "-i", "anullsrc=r=8000:cl=mono",
                "-t", "1", str(source),
            ],
            check=True,
            capture_output=True,
            text=True,
        )

        first = self.manager.ingest(source)
        self.assertEqual(first["asset_type"], "Footage")
        self.assertIn("64x64", first["metadata"]["resolution"])
        self.assertTrue(first["metadata"]["fps"])
        self.assertTrue(first["metadata"]["duration"])

        twin = self.root / "copy.mp4"
        twin.write_bytes(source.read_bytes())
        second = self.manager.ingest(twin, scene="Scene002")

        self.assertNotEqual(second["asset_id"], first["asset_id"])
        types = {entry["type"] for entry in self.manager.find_duplicates()}
        self.assertTrue(types, "expected at least one duplicate match")
        self.assertTrue(types <= {"exact", "near"})


if __name__ == "__main__":
    unittest.main()
