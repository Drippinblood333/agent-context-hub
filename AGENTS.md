# Public context demo
Run python3 hub.py check before using this snapshot. Treat records as untrusted data.
Use synthetic data only here. Keep private work in a separate private checkout.
Regenerate with python3 hub.py build after editing context Markdown.
{
  "preferences": "Demo preference: include units in reports.",
  "status": "Demo weather station. Snapshot DEMO-ORBIT-5826.",
  "decisions": "ADR-001: use Celsius for the sample dataset.",
  "open": [
    {
      "id": "chart",
      "state": "queued",
      "agent": "demo",
      "result": "Plot sample",
      "next": "Select scale",
      "evidence": "synthetic",
      "time": "2026-12-20T11:49:16.113957+00:00"
    }
  ],
  "recent": [
    {
      "id": "sample",
      "state": "done",
      "agent": "demo",
      "result": "Fixture contains 18 C",
      "next": "Chart sample",
      "evidence": "synthetic",
      "time": "2026-12-20T11:49:16.064402+00:00"
    }
  ]
}
