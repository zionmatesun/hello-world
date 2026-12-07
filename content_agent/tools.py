"""Tool implementations. Plain functions so they are testable without the API."""
from __future__ import annotations

import re
from pathlib import Path

# Hard character limits per platform (text posts).
PLATFORM_LIMITS = {
    "x": 280,
    "threads": 500,
    "bluesky": 300,
    "linkedin": 3000,
    "instagram": 2200,
    "facebook": 63206,
    "tiktok": 2200,
    "youtube": 5000,
    "tiktok-script": 6000,
    "youtube-script": 15000,
}


class Workspace:
    """Filesystem sandbox: brand voice, source material, and drafts output."""

    def __init__(self, root: Path | str = "."):
        self.root = Path(root).resolve()
        self.brand_file = self.root / "brand" / "voice.md"
        self.sources_dir = self.root / "sources"
        self.drafts_dir = self.root / "drafts"

    def get_brand_voice(self) -> str:
        if not self.brand_file.exists():
            return "No brand voice file found at brand/voice.md. Use a clear, neutral tone."
        return self.brand_file.read_text()

    def list_sources(self) -> str:
        files = sorted(
            p.relative_to(self.sources_dir).as_posix()
            for p in self.sources_dir.rglob("*")
            if p.is_file() and p.name != ".gitkeep"
        ) if self.sources_dir.exists() else []
        return "\n".join(files) if files else "(no source files)"

    def read_source(self, path: str) -> str:
        target = (self.sources_dir / path).resolve()
        if not target.is_relative_to(self.sources_dir.resolve()):
            return "Error: path must be inside the sources/ directory."
        if not target.is_file():
            return f"Error: no such source file: {path}"
        text = target.read_text(errors="replace")
        return text[:60_000] + ("\n[truncated]" if len(text) > 60_000 else "")

    def save_draft(self, platform: str, slug: str, content: str) -> str:
        platform = platform.lower().strip()
        limit = PLATFORM_LIMITS.get(platform)
        if limit is None:
            return f"Error: unknown platform '{platform}'. Use one of: {', '.join(PLATFORM_LIMITS)}."
        if len(content) > limit:
            return (
                f"Error: draft is {len(content)} characters; {platform} allows {limit}. "
                f"Shorten it by at least {len(content) - limit} characters and call save_draft again."
            )
        slug = re.sub(r"[^a-z0-9]+", "-", slug.lower()).strip("-") or "draft"
        self.drafts_dir.mkdir(exist_ok=True)
        path = self.drafts_dir / f"{platform}-{slug}.md"
        path.write_text(content.strip() + "\n")
        return f"Saved {len(content)}/{limit} chars to {path.relative_to(self.root)}"
