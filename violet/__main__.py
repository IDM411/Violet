"""Trusted local operator CLI; no model-selected commands."""
import argparse
import json
import sqlite3
from .engine import Violet

def main():
    p = argparse.ArgumentParser(prog="python -m violet")
    p.add_argument("--db", default="violet.db")
    sub = p.add_subparsers(dest="command", required=True)
    submit = sub.add_parser("submit")
    submit.add_argument("description")
    submit.add_argument("--workflow", default="development")
    submit.add_argument("--scenario", choices=["success", "failure", "slow"], default="success")
    submit.add_argument("--priority", type=int, default=0)
    submit.add_argument("--retries", type=int, default=0)
    submit.add_argument("--timeout", type=float, default=5)
    run = sub.add_parser("run")
    run.add_argument("--max-tasks", type=int, default=100)
    for name in ("status", "history", "approve", "cancel"):
        sub.add_parser(name).add_argument("id")
    sub.add_parser("demo")
    args = p.parse_args()
    try:
        dispatch(args)
    except KeyError:
        p.error("Unknown task ID")
    except (ValueError, RuntimeError) as exc:
        p.error(str(exc))
    except sqlite3.Error:
        p.error("Database unavailable. Check the path and locks before restarting.")


def dispatch(args):
    v = Violet(args.db)
    if args.command == "submit":
        result = {"id": v.submit(args.description, workflow=args.workflow, scenario=args.scenario,
                                 priority=args.priority, retries=args.retries, timeout=args.timeout)}
    elif args.command == "run":
        v.run(args.max_tasks)
        result = {"worker": "finished"}
    elif args.command == "approve":
        v.store.approve(args.id)
        result = v.store.get(args.id)
    elif args.command == "cancel":
        result = {"cancel_requested": v.store.cancel(args.id)}
    elif args.command == "status":
        result = v.store.get(args.id)
    elif args.command == "history":
        result = v.store.history(args.id)
    else:
        task_id = v.submit("Review a sample project and propose tests")
        v.run()
        restarted = Violet(args.db)
        result = {"task": restarted.store.get(task_id), "history": restarted.store.history(task_id)}
    print(json.dumps(result, indent=2))
if __name__ == "__main__":
    main()
