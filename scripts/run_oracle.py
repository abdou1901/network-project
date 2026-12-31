import argparse
from http.server import HTTPServer

from organizer.oracle.offline_oracle import OfflineOracle, make_handler


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True)
    parser.add_argument("--mode", choices=["hard", "score"], required=True)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--budget", type=int, default=10000)
    args = parser.parse_args()
    oracle = OfflineOracle(args.target, mode=args.mode, budget=args.budget)
    server = HTTPServer((args.host, args.port), make_handler(oracle))
    print(f"{args.mode} oracle listening at http://{args.host}:{args.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
