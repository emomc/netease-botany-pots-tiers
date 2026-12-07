from __future__ import annotations

import shutil
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BP = next(ROOT.glob("behavior_pack_*"))
RP = next(ROOT.glob("resource_pack_*"))
DIST = ROOT / "dist"


def copy_pack(source: Path, target: Path) -> None:
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(
        source,
        target,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"),
    )


def write_zip(source: Path, archive: Path, empty_dirs=()) -> None:
    if archive.exists():
        archive.unlink()
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as handle:
        files = sorted(path for path in source.rglob("*") if path.is_file())
        for path in files:
            handle.write(path, path.relative_to(source).as_posix())
        for directory in empty_dirs:
            marker = directory.rstrip("/") + "/"
            if not any(name.startswith(marker) for name in handle.namelist()):
                handle.writestr(marker, b"")


def main() -> None:
    DIST.mkdir(parents=True, exist_ok=True)
    for old in DIST.glob("BotanyPotsTiers_*"):
        if old.is_dir():
            shutil.rmtree(old)
        else:
            old.unlink()

    with tempfile.TemporaryDirectory(prefix="botany_pots_review_") as temp_name:
        staging = Path(temp_name)
        behavior = staging / "behavior_pack"
        resource = staging / "resource_pack"
        copy_pack(BP, behavior)
        copy_pack(RP, resource)

        # MC Studio's runtime pack probe expects the behavior root to expose
        # an entities directory, even when this addon defines no entities.
        write_zip(
            behavior,
            DIST / "BotanyPotsTiers_Behavior.mcpack",
            empty_dirs=("entities",),
        )
        write_zip(resource, DIST / "BotanyPotsTiers_Resources.mcpack")

        addon = DIST / "BotanyPotsTiers.mcaddon"
        if addon.exists():
            addon.unlink()
        with zipfile.ZipFile(addon, "w", compression=zipfile.ZIP_DEFLATED) as handle:
            for pack in (DIST / "BotanyPotsTiers_Behavior.mcpack", DIST / "BotanyPotsTiers_Resources.mcpack"):
                handle.write(pack, pack.name)

        review_root = staging / "review"
        shutil.copytree(behavior, review_root / "behavior_pack")
        shutil.copytree(resource, review_root / "resource_pack")
        write_zip(
            review_root,
            DIST / "BotanyPotsTiers_CodeReview.zip",
            empty_dirs=("behavior_pack/entities",),
        )

    print("created", DIST / "BotanyPotsTiers.mcaddon")
    print("created", DIST / "BotanyPotsTiers_CodeReview.zip")


if __name__ == "__main__":
    main()
