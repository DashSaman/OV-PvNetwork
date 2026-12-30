"""Synthetic-only comparison with the authoritative Python parser, including IPC."""
import json
from pathlib import Path
import statistics
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "node-agent"))
from core.service.accounting import parse_status


def fixture(count, sep):
    lines = ["HEADER,CLIENT_LIST,Common Name,Real Address,Virtual Address,Virtual IPv6 Address,"
             "Bytes Received,Bytes Sent,Connected Since,Connected Since (time_t),Username,Client ID"]
    lines.extend(f"CLIENT_LIST,demo{i}-Lab,[::1]:{i+1000},,,{i},{i+1},today,{i},,{i}"
                 for i in range(count))
    return ("\n".join(lines) + "\nEND\n").replace(",", sep)


def run(binary):
    with subprocess.Popen([str(Path(binary).resolve())], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          env={}, text=True, encoding="utf-8") as reader:
        def check(text):
            start = time.perf_counter_ns()
            expected = parse_status(text, require_complete=True)
            middle = time.perf_counter_ns()
            reader.stdin.write(json.dumps(text) + "\n")
            reader.stdin.flush()
            observed = json.loads(reader.stdout.readline())
            end = time.perf_counter_ns()
            if expected != observed:
                raise ValueError("shadow output diverged")
            return (middle-start)/1e6, (end-middle)/1e6

        for text in ("END\n", "TITLE,t\n", "CLIENT_LIST,truncated\nEND\n",
                     'CLIENT_LIST,"demo-Lab",127.0.0.1:123,,,8,9,now,1,,3\nEND\n',
                     "CLIENT_LIST,UNDEF,127.0.0.1:456,,,0,0,now,5\nEND\n"):
            check(text)
        for size in (100, 1000, 10000):
            docs = [fixture(size, sep) for sep in (",", "\t")]
            result = [check(docs[i % 2]) for i in range(12)]
            py, go = (round(statistics.median(v), 3) for v in zip(*result))
            print(json.dumps({"sessions": size, "comparisons": len(result),
                              "python_ms": py, "go_including_ipc_ms": go}))
        reader.stdin.close()
        if reader.wait(timeout=5):
            raise RuntimeError("shadow reader exited unsuccessfully")


if __name__ == "__main__":
    run(sys.argv[1])
