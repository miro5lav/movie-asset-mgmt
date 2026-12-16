"""Local film-studio MAM (media asset manager). Run `python mam.py --help` for commands."""
from __future__ import annotations

import argparse
import copy
import json
import re
import sys
import uuid
from pathlib import Path

from mam_models import (
    Asset,
    AssetVersion,
    LineageGraph,
    LineageNode,
    Project,
    Scene,
    Sequence,
    Shot,
)
from mam_services import (
    DuplicateDetector,
    HashService,
    LocalFilesystemStorage,
    MetadataExtractor,
    NotificationService,
    StorageAdapter,
    UploadManager,
    timestamp,
)

# Asset IDs are "AST-" followed by letters, digits, "_" or "-".
AST_ID_PATTERN = re.compile(r"AST-[A-Za-z0-9][A-Za-z0-9_-]*\Z")
# Hierarchy components and metadata field names may not contain path separators.
NAME_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9 ._-]*\Z")

ASSET_TYPE_SCHEMAS: dict[str, dict] = {
    "Audio": {
        "required_fields": ("audio_role",),
        "vocabulary": {
            "audio_role": ("Dialogue", "Music", "Effects", "Ambience", "Foley", "Other")
        },
        "defaults": {"audio_role": "Other"},
    },
    "Footage": {
        "required_fields": ("footage_role",),
        "vocabulary": {
            "footage_role": ("Plate", "VFX", "Proxy", "Reference", "Render", "Other")
        },
        "defaults": {"footage_role": "Plate"},
    },
    "Images": {
        "required_fields": ("image_role",),
        "vocabulary": {
            "image_role": ("Reference", "Texture", "Artwork", "Thumbnail", "Other")
        },
        "defaults": {"image_role": "Reference"},
    },
}


def component(value: str) -> str:
    """Validate one path component of the storage hierarchy."""
    if not value or value in {".", ".."} or not NAME_PATTERN.match(value):
        raise ValueError(
            f"Invalid hierarchy component: {value!r} "
            f"(must match {NAME_PATTERN.pattern})"
        )
    return value


def inferred_asset_type(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".mov", ".mp4", ".mkv"}:
        return "Footage"
    if suffix in {".wav", ".mp3", ".flac"}:
        return "Audio"
    return "Images"


def parse_metadata_fields(items: list[str] | None) -> dict[str, str]:
    fields: dict[str, str] = {}
    for item in items or []:
        key, separator, value = item.partition("=")
        key = key.strip()
        value = value.strip()
        if not separator or not key or not value:
            raise ValueError(f"Metadata must use KEY=VALUE: {item!r}")
        fields[key] = value
    return fields


class AssetManager:
    def __init__(
        self,
        root: Path,
        storage: StorageAdapter | None = None,
        *,
        confirm_defaults: bool = False,
    ) -> None:
        self.root = Path(root).resolve()
        self.storage = storage if storage is not None else LocalFilesystemStorage()
        self.confirm_defaults = confirm_defaults
        self.uploads = UploadManager(self.root / "incoming", self.storage)
        self.metadata = MetadataExtractor()
        self.hashes = HashService()
        self.duplicates = DuplicateDetector()
        self.notifications = NotificationService(self.root / "notifications")

    # ------------------------------------------------------------------ catalog

    def _catalog_path(self, asset_id: str) -> Path:
        if not asset_id or not AST_ID_PATTERN.match(asset_id):
            raise ValueError(
                f"Invalid asset ID: {asset_id!r} "
                "(expected AST- followed by letters, digits, _ or -)"
            )
        return self.root / "catalog" / f"{asset_id}.json"

    def get(self, asset_id: str) -> dict:
        path = self._catalog_path(asset_id)
        if not path.is_file():
            raise FileNotFoundError(f"Asset {asset_id!r} was not found in the catalog")
        return self.storage.read_metadata(path)

    def assets(self) -> list[dict]:
        catalog = self.root / "catalog"
        if not catalog.is_dir():
            return []
        return [
            self.storage.read_metadata(path)
            for path in sorted(catalog.glob("*.json"))
        ]

    def _write(self, record: dict) -> None:
        path = self._catalog_path(record["asset_id"])
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(path.name + ".tmp")
        try:
            temporary.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)

    def _audit(self, event: str, asset_id: str | None) -> None:
        directory = self.root / "audit"
        directory.mkdir(parents=True, exist_ok=True)
        with (directory / "audit.jsonl").open("a", encoding="utf-8") as file:
            file.write(
                json.dumps({"at": timestamp(), "event": event, "asset_id": asset_id})
                + "\n"
            )

    def _project_template(self, project: str) -> dict:
        if not project:
            return {}
        path = self.root / "templates" / f"{project}.json"
        if not path.is_file():
            return {}
        with path.open(encoding="utf-8") as file:
            template = json.load(file)
        if not isinstance(template, dict):
            raise ValueError(f"Project template must be an object: {path}")
        return template

    # --------------------------------------------------------------- exceptions

    def _exception(
        self,
        staged: Path,
        source: Path,
        code: str,
        fields: list[str],
        message: str,
        *,
        project: str | None = None,
        asset_type: str | None = None,
    ) -> dict:
        result = {
            "status": "INGEST_EXCEPTION",
            "outcome": "rejected",
            "source_filename": source.name,
            "project": project,
            "asset_type": asset_type,
            "exception": {"code": code, "fields": fields, "message": message},
        }
        directory = self.root / "audit"
        directory.mkdir(parents=True, exist_ok=True)
        with (directory / "exceptions.jsonl").open("a", encoding="utf-8") as file:
            file.write(json.dumps({"at": timestamp(), **result}) + "\n")
        self._audit("INGEST_EXCEPTION", None)
        return result

    # --------------------------------------------------------------- validation

    def _validate_metadata(
        self,
        values: dict[str, str],
        metadata_fields: dict[str, str],
        extracted: dict,
        template: dict,
    ) -> tuple[dict[str, str], list[str], list[str]]:
        errors: list[str] = []
        missing: list[str] = []

        for key in ("project", "sequence", "scene", "shot", "asset_type"):
            if not values.get(key):
                missing.append(key)
            elif not NAME_PATTERN.match(values[key]):
                errors.append(f"{key} must match {NAME_PATTERN.pattern}")

        schema = ASSET_TYPE_SCHEMAS.get(values.get("asset_type"))
        if schema is None:
            errors.append(f"asset_type must be one of {sorted(ASSET_TYPE_SCHEMAS)}")
            return metadata_fields, missing, errors

        for key, allowed in schema["vocabulary"].items():
            if values.get(key) and values[key] not in allowed:
                errors.append(f"{key} must be one of {list(allowed)} for this project")

        for key in metadata_fields:
            if not NAME_PATTERN.match(key):
                errors.append(f"metadata field name is invalid: {key!r}")

        template_values = template.get("metadata", {})
        if not isinstance(template_values, dict):
            errors.append("template.metadata must be an object")
            template_values = {}

        merged = {**template_values, **metadata_fields}
        defaults = {**schema["defaults"], **template.get("defaults", {})}
        required_fields = template.get("required", schema["required_fields"])

        for field in required_fields:
            if not merged.get(field):
                if self.confirm_defaults and field in defaults:
                    merged[field] = defaults[field]
                else:
                    missing.append(field)

        vocabularies = {**schema["vocabulary"], **template.get("vocabulary", {})}
        for field, allowed in vocabularies.items():
            if field not in merged:
                continue
            canonical = next(
                (item for item in allowed if item.casefold() == str(merged[field]).casefold()),
                None,
            )
            if canonical is None:
                errors.append(f"{field} must be one of {list(allowed)}")
            else:
                merged[field] = canonical

        kind = extracted.get("type")
        if kind == "audio":
            for field in ("duration", "sample_rate", "channels"):
                if not extracted.get(field):
                    errors.append(f"audio metadata missing {field}")
        elif kind == "image":
            for field in ("width", "height"):
                if not extracted.get(field):
                    errors.append(f"image metadata missing {field}")
        elif kind == "video":
            for field in ("duration", "resolution", "fps"):
                if not extracted.get(field):
                    errors.append(f"video metadata missing {field}")

        return merged, missing, errors

    # -------------------------------------------------------------------- ingest

    def ingest(
        self,
        source: Path,
        *,
        project: str | None = None,
        sequence: str | None = None,
        scene: str | None = None,
        shot: str | None = None,
        asset_type: str | None = None,
        asset_id: str | None = None,
        metadata_fields: dict[str, str] | None = None,
    ) -> dict:
        source = Path(source)
        if not source.is_file():
            raise FileNotFoundError(source)

        if asset_id is not None:
            catalog_path = self._catalog_path(asset_id)
            existing = self.get(asset_id) if catalog_path.is_file() else None
        else:
            existing = None

        staged = self.uploads.stage(source)
        identity = asset_id or f"AST-{uuid.uuid4().hex[:12].upper()}"

        values = {
            "project": project,
            "sequence": sequence,
            "scene": scene,
            "shot": shot,
            "asset_type": asset_type,
        }

        if existing:
            for key, value in values.items():
                if value is not None and value != existing.get(key):
                    raise ValueError(f"{key} differs from existing asset {asset_id}")
            values.update({key: existing[key] for key in values if existing.get(key)})

        if not existing and self.confirm_defaults:
            values["project"] = values["project"] or "Default"
            values["sequence"] = values["sequence"] or "Seq001"
            values["scene"] = values["scene"] or "Scene001"
            values["shot"] = values["shot"] or "Shot001"
            values["asset_type"] = values["asset_type"] or inferred_asset_type(staged)

        for key, value in list(values.items()):
            if value is not None:
                try:
                    values[key] = component(value)
                except ValueError as error:
                    return self._exception(
                        staged,
                        source,
                        "INVALID_METADATA",
                        [key],
                        str(error),
                        project=project,
                        asset_type=asset_type,
                    )

        try:
            template = self._project_template(values.get("project"))
        except (OSError, json.JSONDecodeError, ValueError) as error:
            return self._exception(
                staged,
                source,
                "TEMPLATE_ERROR",
                ["template"],
                str(error),
                project=project,
                asset_type=asset_type,
            )

        hierarchy_defaults = template.get("hierarchy_defaults", {})
        if not isinstance(hierarchy_defaults, dict):
            return self._exception(
                staged,
                source,
                "TEMPLATE_ERROR",
                ["hierarchy_defaults"],
                "template.hierarchy_defaults must be an object",
                project=project,
                asset_type=asset_type,
            )

        for key in ("sequence", "scene", "shot", "asset_type"):
            if values.get(key) is None and key in hierarchy_defaults:
                values[key] = hierarchy_defaults[key]
            try:
                if values.get(key) is not None:
                    values[key] = component(values[key])
            except ValueError as error:
                return self._exception(
                    staged, source, "INVALID_METADATA", [key], str(error), project=project
                )

        extracted = self.metadata.extract(staged, source.name)
        metadata, missing, errors = self._validate_metadata(
            values, metadata_fields or {}, extracted, template
        )

        details: list[str] = []
        if missing:
            details.append(f"missing required fields: {', '.join(missing)}")
        if errors:
            details.append(f"validation errors: {'; '.join(errors)}")
        if missing or errors:
            return self._exception(
                staged,
                source,
                "INVALID_METADATA",
                missing + errors,
                "; ".join(details),
                project=values.get("project"),
                asset_type=values.get("asset_type"),
            )

        hashes = self.hashes.hashes(staged)
        fingerprints = self.duplicates.fingerprints(staged, metadata)
        duplicates = self.duplicates.find(hashes, fingerprints, self.assets())
        outcome = (
            "possible duplicate"
            if duplicates
            else "new version" if existing else "new asset"
        )

        project_model = Project(values["project"])
        sequence_model = Sequence(values["sequence"], project_model)
        scene_model = Scene(values["scene"], sequence_model)
        shot_model = Shot(values["shot"], scene_model)
        asset = Asset(identity, shot_model, asset_type=values["asset_type"])

        next_version = (
            max(int(entry["version"][1:]) for entry in existing["version_history"]) + 1
            if existing
            else 1
        )
        version = AssetVersion(asset, next_version)

        destination = (
            self.root
            / "storage"
            / values["project"]
            / values["sequence"]
            / values["scene"]
            / values["asset_type"]
            / identity
            / version.label
            / source.name
        )
        if destination.exists():
            raise FileExistsError(destination)

        self._audit("UPLOAD", identity)
        self.storage.save_file(staged, destination)
        try:
            self._audit("EXTRACTION", identity)
            self._audit("DUPLICATE CHECK", identity)
        except Exception:
            self.storage.remove_file(destination)
            raise

        now = timestamp()
        entry = {
            "version": version.label,
            "source_filename": source.name,
            "content_id": hashes["sha256"],
            "hashes": hashes,
            "fingerprints": fingerprints,
            "metadata": metadata,
            "path": str(destination),
            "duplicates": duplicates,
            "created_at": now,
        }

        graph = LineageGraph.from_dict(existing["lineage"]) if existing else LineageGraph()
        parent = existing["version_history"][-1]["version"] if existing else None
        graph.add(LineageNode(version.label, "RAW Camera File"), parent)

        record = {
            "asset_id": identity,
            "status": "INGESTED",
            "project": values["project"],
            "sequence": values["sequence"],
            "scene": values["scene"],
            "shot": values["shot"],
            "asset_type": values["asset_type"],
            "version": version.label,
            "next_version": next_version + 1,
            "metadata": metadata,
            "hashes": hashes,
            "duplicates": duplicates,
            "ingest_outcome": outcome,
            "outcome": outcome,
            "version_history": existing["version_history"] + [entry] if existing else [entry],
            "lineage": graph.to_dict(),
            "created_at": existing["created_at"] if existing else now,
            "updated_at": now,
        }

        self._write(record)
        self._audit("VERSION CREATED", identity)
        self._audit("INGEST", identity)
        self.notifications.notify(record)
        return record

    # -------------------------------------------------------------------- delete

    @staticmethod
    def _prune_empty(start: Path, stop: Path) -> None:
        current = start
        while current != stop and current.is_dir():
            try:
                next(current.iterdir())
            except StopIteration:
                current.rmdir()
                current = current.parent
            else:
                break

    def delete_version(self, asset_id: str, version: str | None) -> dict:
        if not self._catalog_path(asset_id).is_file():
            raise ValueError(f"Asset {asset_id!r} was not found in the catalog")
        record = self.get(asset_id)

        entry = next(
            (item for item in record["version_history"] if item["version"] == version),
            None,
        )
        if version and entry is None:
            raise ValueError(f"Unknown version {version!r} for asset {asset_id}")

        storage_root = (self.root / "storage").resolve()
        media = (self.root / entry["path"]).resolve() if entry else None
        if media is not None and not media.is_relative_to(storage_root):
            raise ValueError(
                f"Invalid stored media path for {asset_id} {version}: {entry['path']}"
            )
        if media is not None and not media.is_file():
            raise FileNotFoundError(entry["path"])

        remaining = [
            item for item in record["version_history"] if item["version"] != version
        ]
        retained = {item["version"] for item in remaining}

        removed_nodes = {version} if version else set()
        while True:
            children = {
                edge["to"]
                for edge in record["lineage"]["edges"]
                if edge["from"] in removed_nodes and edge["to"] not in retained
            }
            if children <= removed_nodes:
                break
            removed_nodes |= children

        record["lineage"] = {
            "nodes": [
                node for node in record["lineage"]["nodes"]
                if node["id"] not in removed_nodes
            ],
            "edges": [
                edge for edge in record["lineage"]["edges"]
                if edge["from"] not in removed_nodes
                and edge["to"] not in removed_nodes
            ],
        }

        if media is not None and media.is_file():
            media.unlink()
            self._prune_empty(media.parent, storage_root)

        if remaining:
            latest = remaining[-1]
            record["version_history"] = remaining
            record["version"] = latest["version"]
            record["next_version"] = int(latest["version"][1:]) + 1
            record["metadata"] = latest["metadata"]
            record["duplicates"] = latest["duplicates"]
        else:
            self._catalog_path(asset_id).unlink(missing_ok=True)

        record["updated_at"] = timestamp()
        self._audit("VERSION DELETED", asset_id)
        return {"asset_id": asset_id, "version": version, "deleted": True}

    def delete_all(self, asset_id: str) -> dict:
        if not self._catalog_path(asset_id).is_file():
            raise ValueError(f"Asset {asset_id!r} was not found in the catalog")
        record = self.get(asset_id)
        versions = [entry["version"] for entry in record["version_history"]]
        for version in reversed(versions):
            entry = next(
                item for item in record["version_history"]
                if item["version"] == version
            )
            media = self.root / entry["path"]
            if not media.is_file():
                raise FileNotFoundError(entry["path"])
        for version in reversed(versions):
            self.delete_version(asset_id, version)
        return {"asset_id": asset_id, "versions": versions, "deleted": True}

    # -------------------------------------------------------------------- search

    def search(self, **filters: str | None) -> list[dict]:
        return [
            record
            for record in self.assets()
            if all(value is None or record.get(key) == value
                   for key, value in filters.items())
        ]

    def find_by_project(self, value: str) -> list[dict]:
        return self.search(project=value)

    def find_by_sequence(self, value: str) -> list[dict]:
        return self.search(sequence=value)

    def find_by_scene(self, value: str) -> list[dict]:
        return self.search(scene=value)

    def find_by_shot(self, value: str) -> list[dict]:
        return self.search(shot=value)

    def find_by_asset_type(self, value: str) -> list[dict]:
        return self.search(asset_type=value)

    def find_by_status(self, value: str) -> list[dict]:
        return self.search(status=value)

    def find_duplicates(self) -> list[dict]:
        return [
            {
                "asset_id": record["asset_id"],
                "version": version["version"],
                "duplicate_of": match,
            }
            for record in self.assets()
            for version in record["version_history"]
            for match in version["duplicates"]
        ]

    # ------------------------------------------------------------------- lineage

    def lineage(self, asset_id: str) -> dict:
        return self.get(asset_id)["lineage"]

    def add_lineage_stage(self, asset_id: str, stage: str, parent: str) -> dict:
        record = self.get(asset_id)
        graph = LineageGraph.from_dict(record["lineage"])
        graph.add(LineageNode(stage, "Manual Stage"), parent)
        record["lineage"] = graph.to_dict()
        record["updated_at"] = timestamp()
        self._write(record)
        self._audit("LINEAGE STAGE ADDED", asset_id)
        return record["lineage"]


# ------------------------------------------------------------------------ CLI

def main() -> None:
    parser = argparse.ArgumentParser(
        prog="mam.py", description="Local film-studio MAM"
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path("mam"),
        help="Directory holding incoming, storage, catalog, audit and notifications",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    upload = commands.add_parser("upload", help="Ingest a file, or all files in incoming/")
    upload.add_argument("file", type=Path, nargs="?", help="File to ingest (default: incoming/)")
    for field in ("project", "sequence", "scene", "shot", "asset_type", "asset_id"):
        upload.add_argument(f"--{field}", help=f"Override the {field.replace('_', ' ')}")
    upload.add_argument(
        "--metadata",
        action="append",
        default=[],
        metavar="KEY=VALUE",
        help="Custom metadata; may be supplied more than once",
    )
    upload.add_argument(
        "--confirm-defaults",
        action="store_true",
        help="Explicitly accept configured defaults for missing metadata",
    )

    search = commands.add_parser("search", help="Filter catalog records")
    for field in ("project", "sequence", "scene", "shot", "asset_type", "status"):
        search.add_argument(f"--{field}")
    search.add_argument(
        "--duplicates",
        action="store_true",
        help="Only records with exact and near duplicate matches",
    )

    commands.add_parser("duplicates", help="List exact and near duplicate matches")
    commands.add_parser("assets", help="List catalog records")

    delete = commands.add_parser("delete", help="Delete one version, or all versions after confirmation")
    delete.add_argument("asset_id")
    delete.add_argument("--version", help="Version to delete (e.g. v001); omit to delete all")

    lineage = commands.add_parser("lineage", help="Show or extend an asset's lineage DAG")
    lineage.add_argument("asset_id")
    lineage.add_argument("--add-stage", help="New node ID (requires --parent)")
    lineage.add_argument("--parent", help="Existing node ID (requires --add-stage)")

    args = parser.parse_args()
    manager = AssetManager(args.root, confirm_defaults=getattr(args, "confirm_defaults", False))
    result: object

    if args.command == "upload":
        try:
            metadata_fields = parse_metadata_fields(args.metadata)
        except ValueError as error:
            parser.error(str(error))
            return
        options = {
            key: getattr(args, key)
            for key in ("project", "sequence", "scene", "shot", "asset_type", "asset_id")
        }
        options["metadata_fields"] = metadata_fields
        files = [args.file] if args.file else manager.uploads.pending()
        results = [manager.ingest(file, **options) for file in files]
        result = results if len(results) != 1 else results[0]

    elif args.command == "search":
        result = manager.search(
            **{
                key: getattr(args, key)
                for key in ("project", "sequence", "scene", "shot", "asset_type", "status")
            }
        )
        if getattr(args, "duplicates", False):
            result = [
                record for record in result
                if any(entry["duplicates"] for entry in record["version_history"])
            ]

    elif args.command == "duplicates":
        result = manager.find_duplicates()

    elif args.command == "assets":
        result = manager.assets()

    elif args.command == "delete":
        try:
            if args.version:
                result = manager.delete_version(args.asset_id, args.version)
            else:
                print(
                    f"Delete all versions of {args.asset_id} and their stored media? [y/N] ",
                    end="",
                    file=sys.stderr,
                )
                answer = input()
                if answer.strip().lower() in {"y", "yes"}:
                    result = manager.delete_all(args.asset_id)
                else:
                    result = {"asset_id": args.asset_id, "deleted": False, "cancelled": True}
        except (FileNotFoundError, ValueError, EOFError) as error:
            parser.error(str(error))
            return

    else:  # lineage
        if bool(args.add_stage) != bool(args.parent):
            parser.error("--add-stage and --parent must be supplied together")
        result = (
            manager.add_lineage_stage(args.asset_id, args.add_stage, args.parent)
            if args.add_stage
            else manager.lineage(args.asset_id)
        )

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
