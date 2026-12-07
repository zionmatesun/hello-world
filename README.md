# Content agent

A Python CLI agent (Claude API + tool runner) that turns a brief into platform-native
social posts in your brand voice, grounded in your own source material.

## Setup
```bash
pip install -r requirements.txt
ant auth login   # or: export ANTHROPIC_API_KEY=...
```
1. Copy `brand/voice.example.md` to `brand/voice.md` (git-ignored, stays private) and edit it with your voice and rules.
2. Drop articles (also git-ignored), notes or transcripts into `sources/`.

## Use
```bash
python -m content_agent "Announce our v2 launch, focus on faster onboarding" -p linkedin,x,threads
python -m content_agent "Take on the AI agents hype" --research
```
Drafts land in `drafts/<platform>-<slug>.md`. The agent only saves drafts; you review and publish.

## How it works
Claude (`claude-opus-5-5`, adaptive thinking) loops over four tools: `get_brand_voice`,
`list_sources`/`read_source` (sandboxed to `sources/`), and `save_draft` (enforces per-platform
character limits so the model self-corrects). `--research` adds Anthropic's web search tool.

## Test
```bash
pytest
```
