"""Populate a local Portfolio learning store with labeled synthetic operations."""

import argparse
import os
from pathlib import Path
from urllib.parse import urlsplit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--learning-dir", required=True, type=Path, help="Local Portfolio learning directory.")
    parser.add_argument("--emulator", default="127.0.0.1:8088", help="Local Firestore emulator host and port.")
    parser.add_argument("--project", default="demo-self-improving-ai-local", help="Project used by the emulator.")
    args = parser.parse_args()
    endpoint = urlsplit(f"//{args.emulator}")
    if endpoint.hostname not in {"127.0.0.1", "localhost", "::1"} or not endpoint.port:
        parser.error("Use a loopback Firestore emulator address with a port.")
    os.environ.update(FIRESTORE_EMULATOR_HOST=args.emulator, GOOGLE_CLOUD_PROJECT=args.project,
                      SIA_GOOGLE_CLOUD_PROJECT=args.project, SIA_WORKSPACE_STORE="local",
                      SIA_PORTFOLIO_LEARNING_DIR=str(args.learning_dir.resolve()),
                      SIA_PORTFOLIO_API_KEY="")
    from self_improving_ai.agents.portfolio.demo import HOUSEHOLDS, seed
    from self_improving_ai.agents.portfolio.learning import DEFAULT_FACTORY, Journal

    os.environ["SIA_PORTFOLIO_LEARNER_FACTORY"] = DEFAULT_FACTORY
    installed = seed()
    for client in HOUSEHOLDS:
        count = Journal().view(client)["total_events"]
        status = "seeded" if client in installed else "unchanged"
        print(f"{client}: {count} operations ({status}).")


if __name__ == "__main__":
    main()
