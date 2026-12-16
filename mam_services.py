"""Local storage and media-analysis services."""
from __future__ import annotations

import hashlib
import json
import mimetypes
import shutil
import struct
import subprocess
import uuid
import wave
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

import imagehash
from PIL import Image


def timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


# ---------------------------------------------------------------- storage


class StorageAdapter(ABC):
    @abstractmethod
    def save_file(self, source: Path, destination: Path) -> Path:
        """Move a file into managed storage without replacing another version."""

    @abstractmethod
    def copy_file(self, source: Path, destination: Path) -> Path:
        """Copy a file without replacing an existing file."""

    @abstractmethod
    def list_files(self, directory: Path) -> list[Path]:
        """List files directly inside a directory."""

    @abstractmethod
    def read_metadata(self, path: Path) -> dict:
        """Read a JSON catalog record."""


class LocalFilesystemStorage(StorageAdapter):
    def save_file(self, source: Path, destination: Path) -> Path:
        self.copy_file(source, destination)
        source.unlink()
        return destination

    def copy_file(self, source: Path, destination: Path) -> Path:
        destination.parent.mkdir(parents=True, exist_ok=True)
        # "xb" refuses to clobber an existing version (FileExistsError).
        with source.open("rb") as input_file, destination.open("xb") as output_file:
            try:
                shutil.copyfileobj(input_file, output_file)
            except Exception:
                output_file.close()
                destination.unlink(missing_ok=True)
                raise
        return destination

    def list_files(self, directory: Path) -> list[Path]:
        if not directory.exists():
            return []
        return sorted(path for path in directory.iterdir() if path.is_file())

    def read_metadata(self, path: Path) -> dict:
        with path.open(encoding="utf-8") as file:
            return json.load(file)


class UploadManager:
    def __init__(self, incoming: Path, storage: StorageAdapter) -> None:
        self.incoming = Path(incoming)
        self.storage = storage

    def pending(self) -> list[Path]:
        return self.storage.list_files(self.incoming)

    def stage(self, source: Path) -> Path:
        source = Path(source)
        if not source.is_file():
            raise FileNotFoundError(source)
        self.incoming.mkdir(parents=True, exist_ok=True)
        if source.resolve().parent == self.incoming.resolve():
            return source
        target = self.incoming / source.name
        try:
            return self.storage.copy_file(source, target)
        except FileExistsError:
            while True:
                target = self.incoming / f"{source.stem}-{uuid.uuid4()}{source.suffix}"
                try:
                    return self.storage.copy_file(source, target)
                except FileExistsError:
                    continue


# ---------------------------------------------------------------- analysis


class MetadataExtractor:
    def extract(self, path: Path) -> dict:
        path = Path(path)
        stat = path.stat()
        mime_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        kind = mime_type.split("/", 1)[0]
        metadata: dict = {
            "filename": path.name,
            "extension": path.suffix.lower(),
            "creation_time": datetime.fromtimestamp(stat.st_ctime, timezone.utc).isoformat(),
            "modified_time": datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat(),
            "file_size": stat.st_size,
            "mime_type": mime_type,
            "type": kind,
        }
        if kind == "image":
            with Image.open(path) as image:
                metadata.update(
                    width=image.width, height=image.height, color_space=image.mode
                )
        elif kind in {"audio", "video"}:
            metadata.update(self._probe(path, kind))
        return metadata

    @staticmethod
    def _probe(path: Path, kind: str) -> dict:
        completed = subprocess.run(
            [
                "ffprobe", "-v", "error",
                "-show_format", "-show_streams", "-of", "json", str(path),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        probe = json.loads(completed.stdout)
        stream = next(
            (item for item in probe.get("streams", []) if item.get("codec_type") == kind),
            None,
        )
        if stream is None:
            raise ValueError(f"No {kind} stream in {path}")

        metadata: dict = {}
        fmt = probe.get("format", {})
        metadata["duration"] = float(fmt.get("duration", stream.get("duration", 0)))
        if fmt.get("bit_rate"):
            metadata["bitrate"] = int(fmt["bit_rate"])

        if kind == "video":
            metadata["resolution"] = f"{stream['width']}x{stream['height']}"
            metadata["codec"] = stream.get("codec_name")
            numerator, _, denominator = stream.get("avg_frame_rate", "0/1").partition("/")
            rate = float(denominator or 0)
            metadata["fps"] = float(numerator or 0) / rate if rate else 0.0
        else:
            metadata["sample_rate"] = int(stream["sample_rate"])
            metadata["channels"] = int(stream["channels"])
        return metadata


class HashService:
    def hashes(self, path: Path) -> dict[str, str]:
        sha256, md5 = hashlib.sha256(), hashlib.md5()
        with Path(path).open("rb") as file:
            for chunk in iter(lambda: file.read(1024 * 1024), b""):
                sha256.update(chunk)
                md5.update(chunk)
        return {"sha256": sha256.hexdigest(), "md5": md5.hexdigest()}


class DuplicateDetector:
    def __init__(self, frame_interval: int = 10) -> None:
        self.frame_interval = max(1, frame_interval)

    # -- fingerprints ----------------------------------------------------

    @staticmethod
    def _image_hashes(image: Image.Image) -> dict[str, str]:
        return {"phash": str(imagehash.phash(image)), "dhash": str(imagehash.dhash(image))}

    def fingerprints(self, path: Path, metadata: dict) -> dict:
        kind = metadata.get("type")
        if kind == "image":
            with Image.open(path) as image:
                return self._image_hashes(image)
        if kind == "audio":
            return self._audio_hashes(path)
        if kind != "video":
            return {}

        frames: list[dict[str, str]] = []
        duration = max(1, int(float(metadata.get("duration") or 0)))
        for second in range(0, duration, self.frame_interval):
            completed = subprocess.run(
                [
                    "ffmpeg", "-v", "error",
                    "-ss", str(second), "-i", str(path),
                    "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "pipe:1",
                ],
                check=True,
                capture_output=True,
            )
            if not completed.stdout:
                raise ValueError(f"No video frame at {second}s: {path}")
            with Image.open(BytesIO(completed.stdout)) as frame:
                frames.append(self._image_hashes(frame))
        return {"frames": frames}

    @staticmethod
    def _audio_samples(path: Path) -> list[float]:
        try:
            with wave.open(str(path), "rb") as audio:
                channels = audio.getnchannels()
                sample_width = audio.getsampwidth()
                raw = audio.readframes(audio.getnframes())
                if sample_width == 1:
                    values = [(sample - 128) / 128 for sample in raw]
                elif sample_width == 2:
                    values = [sample / 32768 for sample in struct.unpack(f"<{len(raw) // 2}h", raw)]
                elif sample_width == 3:
                    values = [
                        int.from_bytes(raw[index:index + 3], "little", signed=True) / 8388608
                        for index in range(0, len(raw), 3)
                    ]
                elif sample_width == 4:
                    values = [sample / 2147483648 for sample in struct.unpack(f"<{len(raw) // 4}i", raw)]
                else:
                    return []
        except (wave.Error, EOFError):
            completed = subprocess.run(
                ["ffmpeg", "-v", "error", "-i", str(path),
                 "-ac", "1", "-ar", "8000", "-f", "s16le", "pipe:1"],
                check=True,
                capture_output=True,
            )
            raw = completed.stdout
            values = [sample / 32768 for sample in struct.unpack(f"<{len(raw) // 2}h", raw)]
            channels = 1

        if channels > 1:
            values = [
                sum(values[index:index + channels]) / channels
                for index in range(0, len(values), channels)
            ]
        return values

    def _audio_hashes(self, path: Path) -> dict[str, str]:
        samples = self._audio_samples(path)
        if not samples:
            return {}
        bins = 64
        step = max(1, len(samples) // bins)
        energies = [
            sum(sample * sample for sample in samples[index:index + step])
            / max(1, len(samples[index:index + step]))
            for index in range(0, len(samples), step)
        ][:bins]
        peak = max(energies, default=0)
        quantized = [
            round(15 * energy / peak) if peak else 0 for energy in energies
        ]
        quantized.extend([0] * (bins - len(quantized)))
        return {"audio_energy": "".join(f"{value:x}" for value in quantized)}

    # -- scoring ------------------------------------------------------------

    @staticmethod
    def _hamming(left: str, right: str) -> float:
        """Fraction of differing bits between two equal-length image hashes."""
        if not left or len(left) != len(right):
            return 1.0
        return sum(1 for first, second in zip(left, right) if first != second) / len(left)

    @staticmethod
    def _similarity(left: dict, right: dict) -> float:
        if left.get("audio_energy") and right.get("audio_energy"):
            if len(left["audio_energy"]) != len(right["audio_energy"]):
                return 0.0
            difference = sum(
                abs(int(first, 16) - int(second, 16))
                for first, second in zip(left["audio_energy"], right["audio_energy"])
            )
            return 1 - difference / (15 * len(left["audio_energy"]))

        if left.get("phash") and right.get("phash") and left.get("dhash") and right.get("dhash"):
            total = 0.0
            for name in ("phash", "dhash"):
                total += DuplicateDetector._hamming(left[name], right[name])
            return 1 - total / 2

        return 0.0

    def find(
        self, hashes: dict, fingerprints: dict, records: list[dict], asset_id: str
    ) -> list[dict]:
        matches: list[dict] = []
        for record in records:
            if record["asset_id"] == asset_id:
                continue
            for version in record["version_history"]:
                score: float | None = None
                if hashes["sha256"] == version["hashes"]["sha256"]:
                    score, match_type = 1.0, "exact"
                else:
                    old = version.get("fingerprints", {})
                    if fingerprints.get("phash") and old.get("phash"):
                        score = self._similarity(fingerprints, old)
                    elif fingerprints.get("audio_energy") and old.get("audio_energy"):
                        score = self._similarity(fingerprints, old)
                    elif fingerprints.get("frames") and old.get("frames"):
                        scores = [
                            self._similarity(first, second)
                            for first, second in zip(fingerprints["frames"], old["frames"])
                        ]
                        score = sum(scores) / max(1, max(
                            len(fingerprints["frames"]), len(old["frames"])
                        ))
                    else:
                        score = None
                    match_type = "near"
                if score is not None and score >= 0.9:
                    matches.append({
                        "asset1": asset_id,
                        "asset2": record["asset_id"],
                        "version": version["version"],
                        "score": round(score, 4),
                        "type": match_type,
                    })
        return matches


class NotificationService:
    def __init__(self, directory: Path) -> None:
        self.directory = Path(directory)

    def notify(self, record: dict) -> None:
        self.directory.mkdir(parents=True, exist_ok=True)
        message = (
            "NEW ASSET INGESTED\n"
            f"Project: {record['project']}\n"
            f"Scene: {record['scene']}\n"
            f"Shot: {record['shot']}\n"
            f"Asset ID: {record['asset_id']}\n"
            "Status: READY_FOR_REVIEW\n"
        )
        (self.directory / f"{record['asset_id']}-{record['version']}.txt").write_text(
            message, encoding="utf-8"
        )
