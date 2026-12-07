"""The agent: Claude + tool runner, with brand voice, sources and draft tools."""
from __future__ import annotations

import anthropic
from anthropic import beta_tool

from .tools import PLATFORM_LIMITS, Workspace

MODEL = "claude-opus-5-5"

SYSTEM = """You are a social media content agent. You turn a brief into publish-ready \
posts for the requested platforms.

Process:
1. Call get_brand_voice first and follow it strictly.
2. If source material is relevant, call list_sources and read_source. Ground every \
factual claim in the sources (or web research, if enabled). Never invent statistics, \
quotes, customers or results; if a fact is missing, leave it out.
3. Write one native-feeling post per requested platform (not the same text pasted \
everywhere): respect each platform's length, formatting and norms.
4. Save each post with save_draft. If it reports a length error, shorten and retry.
4b. "tiktok-script" and "youtube-script" are spoken video scripts: write for the ear with a hook, beats, on-screen text notes and a call to action.
5. Finish with a short summary: what you wrote, which claims came from which source, \
and anything the human should verify before publishing.

You only save drafts. A human reviews and publishes them."""


def build_tools(ws: Workspace):
    @beta_tool
    def get_brand_voice() -> str:
        """Return the brand voice and guidelines document. Call this before writing."""
        return ws.get_brand_voice()

    @beta_tool
    def list_sources() -> str:
        """List the source files (articles, notes, transcripts) available to draw from."""
        return ws.list_sources()

    @beta_tool
    def read_source(path: str) -> str:
        """Read one source file.

        Args:
            path: File path relative to the sources/ directory, as returned by list_sources.
        """
        return ws.read_source(path)

    @beta_tool
    def save_draft(platform: str, slug: str, content: str) -> str:
        """Save a finished post draft to disk. Validates the platform's character limit.

        Args:
            platform: One of: x, threads, bluesky, linkedin, instagram, facebook, tiktok, youtube, tiktok-script, youtube-script.
            slug: Short kebab-case name for the post, e.g. "launch-announcement".
            content: The full post text exactly as it should be published.
        """
        return ws.save_draft(platform, slug, content)

    return [get_brand_voice, list_sources, read_source, save_draft]


def run(
    brief: str,
    platforms: list[str],
    workspace: str = ".",
    research: bool = False,
    fallbacks: bool = True,
    client: anthropic.Anthropic | None = None,
) -> str:
    """Run the agent and return its final summary text."""
    bad = [p for p in platforms if p not in PLATFORM_LIMITS]
    if bad:
        raise ValueError(f"Unknown platform(s): {bad}. Supported: {list(PLATFORM_LIMITS)}")

    client = client or anthropic.Anthropic()
    tools: list = build_tools(Workspace(workspace))
    if research:
        tools.append({"type": "web_search_20260318", "name": "web_search", "max_uses": 5})

    extra = {}
    if fallbacks:
        extra = {"betas": ["server-side-fallback-2026-07-01"], "fallbacks": "default"}

    runner = client.beta.messages.tool_runner(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM,
        thinking={"type": "adaptive"},
        output_config={"effort": "high"},
        tools=tools,
        max_iterations=25,
        messages=[{
            "role": "user",
            "content": f"Platforms: {', '.join(platforms)}\n\nBrief:\n{brief}",
        }],
        **extra,
    )
    final = runner.until_done()
    if final.stop_reason == "refusal":
        return f"Request was declined (details: {final.stop_details})."
    return "".join(b.text for b in final.content if b.type == "text")
