# test_phase14.py  (temporary — delete when done)
from src.pipeline.pipeline import process_log
from src.ai.graph import run_incident_workflow

benign_log = """2026-07-03 09:00:01 INFO  web-service Health check OK
2026-07-03 09:00:05 INFO  web-service Served 200 in 45ms
2026-07-03 09:00:09 WARN  web-service Cache miss for key user:42"""

summary = process_log(benign_log).summary()
result = run_incident_workflow(summary)

print("\n--- SUPERVISOR DECISION TRAIL ---")
for line in result.get("supervisor_log", []):
    print("  ", line)
print("\nseverity :", result["report"]["severity"])
print("deep_dive present?:", "deep_dive" in result)   # expect False
print("report present? :", "report" in result)        # expect True


severe_log = """2026-07-03 14:03:22 ERROR [payment-service] Database connection timeout after 5000ms
2026-07-03 14:03:22 ERROR [payment-service] Failed to process order req-48213
2026-07-03 14:03:23 CRITICAL [payment-service] Connection pool exhausted
2026-07-03 14:03:25 ERROR [payment-service] HTTP 500 returned to checkout
2026-07-03 14:03:26 WARN [payment-service] Retry queue growing: 1204 pending"""

summary = process_log(severe_log).summary()
result = run_incident_workflow(summary)

print("\n--- SUPERVISOR DECISION TRAIL (severe) ---")
for line in result.get("supervisor_log", []):
    print("  ", line)
print("\nseverity :", result["report"]["severity"])
print("deep_dive present?:", "deep_dive" in result)   # expect True now

