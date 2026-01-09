#!/usr/bin/env python

import argparse
import json
import sys

from backendnew.client import MindCloneClient


def main(argv=None):
    parser = argparse.ArgumentParser(description="MindClone CLI")
    parser.add_argument("--base-url", default="http://127.0.0.1:8001", help="Backend base URL")
    parser.add_argument("--cid", default=None, help="Correlation ID")

    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("health", help="Check health")
    sub.add_parser("metrics", help="Get JSON metrics")
    sub.add_parser("metrics-prom", help="Get Prometheus metrics")

    p_embed = sub.add_parser("embed", help="Generate embeddings")
    p_embed.add_argument("text", help="Text to embed")

    p_ingest = sub.add_parser("ingest", help="Ingest single document")
    p_ingest.add_argument("text", help="Text to ingest")
    p_ingest.add_argument("--source", default=None, help="Source label")

    p_batch = sub.add_parser("batch", help="Batch ingest documents")
    p_batch.add_argument("file", help="JSONL file with {text, source}")

    p_query = sub.add_parser("query", help="Ask a question")
    p_query.add_argument("question", help="Question to ask")

    args = parser.parse_args(argv)
    client = MindCloneClient(base_url=args.base_url, correlation_id=args.cid)

    try:
        if args.cmd == "health":
            print(json.dumps(client.health(), indent=2))
        elif args.cmd == "metrics":
            print(json.dumps(client.metrics(), indent=2))
        elif args.cmd == "metrics-prom":
            print(client.metrics_prom())
        elif args.cmd == "embed":
            print(json.dumps(client.embeddings(args.text), indent=2))
        elif args.cmd == "ingest":
            print(json.dumps(client.ingest(args.text, source=args.source), indent=2))
        elif args.cmd == "batch":
            items = []
            with open(args.file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    obj = json.loads(line)
                    items.append({"text": obj["text"], "source": obj.get("source")})
            print(json.dumps(client.ingest_batch(items), indent=2))
        elif args.cmd == "query":
            print(json.dumps(client.query(args.question), indent=2))
        else:
            parser.error("Unknown command")
    finally:
        client.close()


if __name__ == "__main__":
    main()
