"""End-to-end host process latency: BloodTerminal wrapper vs direct local subprocess."""
import json, statistics, subprocess, time
def measure(argv):
    samples=[]
    for i in range(45):
        started=time.perf_counter_ns()
        p=subprocess.run(argv, capture_output=True,timeout=10,check=True)
        elapsed=(time.perf_counter_ns()-started)/1_000_000
        if i>=5: samples.append(elapsed)
    samples.sort()
    return {"samples":len(samples),"median_ms":round(statistics.median(samples),4),"p95_ms":round(samples[37],4)}
direct=measure(["/usr/bin/printf","%s","hello"])
wrapped=measure(["./app","run","2000","/usr/bin/printf","%s","hello"])
print("PROCESS_BENCH "+json.dumps({"direct":direct,"blood_terminal":wrapped}))
