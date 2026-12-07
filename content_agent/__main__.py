import argparse

from .agent import run
from .tools import PLATFORM_LIMITS


def main() -> None:
    p = argparse.ArgumentParser(prog="content_agent", description="Draft social posts with Claude.")
    p.add_argument("brief", help="What to write about (topic, angle, goal).")
    p.add_argument("-p", "--platforms", default="linkedin,x",
                   help=f"Comma-separated: {','.join(PLATFORM_LIMITS)} (default: linkedin,x)")
    p.add_argument("-w", "--workspace", default=".", help="Dir containing brand/, sources/, drafts/")
    p.add_argument("--research", action="store_true", help="Allow web search for fresh facts.")
    p.add_argument("--no-fallbacks", action="store_true", help="Disable server-side refusal fallbacks.")
    a = p.parse_args()
    print(run(a.brief, [x.strip().lower() for x in a.platforms.split(",") if x.strip()],
              a.workspace, a.research, not a.no_fallbacks))


main()
