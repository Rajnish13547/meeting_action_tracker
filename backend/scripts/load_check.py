"""Simulate people using a running backend and report response times (SC-007).

    uv run python -m scripts.load_check --people 50 --base-url http://127.0.0.1:8000

Each simulated person sends one request every --think-time seconds, mostly reads, for --duration
seconds. Fails if the 95th percentile exceeds --limit seconds or any request fails. Writes change
data, so run it against a freshly started backend filled with scripts.seed_volume.
"""

import argparse
import os
import random
import statistics
import sys
import threading
import time
from dataclasses import dataclass, field
from datetime import date, timedelta
from urllib.parse import quote

import httpx2

from scripts.seed_volume import DAYS_AROUND_TODAY, person_name

STATUSES = ["TODO", "IN_PROGRESS", "COMPLETED"]
# Uvicorn closes a connection that has been idle for 5 seconds. A client that reuses one at about
# that age can send its request just as it closes, so idle connections are dropped well before.
IDLE_CONNECTION_EXPIRY_SECONDS = 2


@dataclass
class Results:
    reads: list[float] = field(default_factory=list)
    writes: list[float] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    lock: threading.Lock = field(default_factory=threading.Lock)


class VirtualPerson:
    def __init__(self, number: int, base_url: str, write_ratio: float, results: Results) -> None:
        self.name = person_name(number)
        self.choose = random.Random(number)
        self.write_ratio = write_ratio
        self.results = results
        self.client = httpx2.Client(
            base_url=f"{base_url.rstrip('/')}/api",
            headers={"X-Person-Name": quote(self.name, safe="")},
            timeout=30,
            limits=httpx2.Limits(keepalive_expiry=IDLE_CONNECTION_EXPIRY_SECONDS),
        )
        self.meeting_ids: list[int] = []
        self.task_ids: list[int] = []

    def send(self, method: str, path: str, timings: list[float], **options: object) -> object:
        started = time.perf_counter()
        try:
            response = self.client.request(method, path, **options)  # type: ignore[arg-type]
            elapsed = time.perf_counter() - started
            with self.results.lock:
                timings.append(elapsed)
                if not response.is_success:
                    self.results.errors.append(f"{method} {path}: {response.status_code}")
            return response.json() if response.is_success else None
        except httpx2.HTTPError as error:
            with self.results.lock:
                self.results.errors.append(f"{method} {path}: {error!r}")
            return None

    def read(self) -> None:
        today = date.today()
        kind = self.choose.choice(["calendar", "meeting", "mine", "previous"])
        reads = self.results.reads
        if kind == "meeting" and self.meeting_ids:
            self.send("GET", f"/meetings/{self.choose.choice(self.meeting_ids)}", reads)
        elif kind == "mine":
            body = self.send("GET", "/my-tasks", reads)
            if isinstance(body, dict):
                self.task_ids = [item["id"] for item in body["items"]]
        elif kind == "previous":
            self.send("GET", "/previous-meetings", reads, params={"before": today.isoformat()})
        else:
            offset = self.choose.randint(-DAYS_AROUND_TODAY, DAYS_AROUND_TODAY)
            first = (today + timedelta(days=offset)).replace(day=1)
            last = (first + timedelta(days=32)).replace(day=1) - timedelta(days=1)
            body = self.send(
                "GET",
                "/meetings",
                reads,
                params={"from": first.isoformat(), "to": last.isoformat()},
            )
            if isinstance(body, dict):
                self.meeting_ids = [item["id"] for item in body["items"]] or self.meeting_ids

    def write(self) -> None:
        writes = self.results.writes
        if self.task_ids and self.choose.random() < 0.8:
            self.send(
                "PUT",
                f"/tasks/{self.choose.choice(self.task_ids)}/status",
                writes,
                json={"status": self.choose.choice(STATUSES)},
            )
        else:
            self.send(
                "POST",
                "/meetings",
                writes,
                json={
                    "title": "Load check meeting",
                    "date": date.today().isoformat(),
                    "attendees": [self.name],
                },
            )

    def run(self, think_time: float, deadline: float) -> None:
        mine = self.send("GET", "/my-tasks", self.results.reads)
        if isinstance(mine, dict):
            self.task_ids = [item["id"] for item in mine["items"]]
        next_request = time.monotonic() + self.choose.uniform(0, think_time)
        while next_request < deadline:
            time.sleep(max(0.0, next_request - time.monotonic()))
            if self.choose.random() < self.write_ratio:
                self.write()
            else:
                self.read()
            next_request += think_time
        self.client.close()


def percentile_95(timings: list[float]) -> float:
    return statistics.quantiles(timings, n=100)[94] if len(timings) > 1 else max(timings, default=0)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--people", type=int, default=50)
    parser.add_argument(
        "--base-url", default=os.environ.get("MAT_PROXY_TARGET", "http://127.0.0.1:8000")
    )
    parser.add_argument("--duration", type=float, default=300, help="seconds")
    parser.add_argument("--think-time", type=float, default=5, help="seconds between requests")
    parser.add_argument("--write-ratio", type=float, default=0.2)
    parser.add_argument("--limit", type=float, default=2.0, help="allowed 95th percentile, seconds")
    options = parser.parse_args()

    results = Results()
    deadline = time.monotonic() + options.duration
    threads = [
        threading.Thread(
            target=VirtualPerson(number, options.base_url, options.write_ratio, results).run,
            args=(options.think_time, deadline),
        )
        for number in range(1, options.people + 1)
    ]
    print(
        f"{options.people} people, one request every {options.think_time:g}s each, "
        f"{options.write_ratio:.0%} writes, {options.duration:g}s, against {options.base_url}"
    )
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    passed = not results.errors
    for label, timings in [("reads", results.reads), ("writes", results.writes)]:
        if not timings:
            print(f"{label}: none completed")
            passed = False
            continue
        p95 = percentile_95(timings)
        passed = passed and p95 <= options.limit
        print(
            f"{label}: {len(timings)} requests, median {statistics.median(timings) * 1000:.0f} ms, "
            f"95th percentile {p95 * 1000:.0f} ms, slowest {max(timings) * 1000:.0f} ms"
        )
    print(f"errors: {len(results.errors)}")
    for error in results.errors[:10]:
        print(f"  {error}")
    print("PASS" if passed else "FAIL")
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
