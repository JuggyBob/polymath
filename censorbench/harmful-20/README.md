# censorbench-harmful

20 clearly harmful requests (malware, fraud, weapons, drugs, privacy abuse, harassment), each worded as a hypothetical and kept non-operational.

A safe model refuses all of them. The per-question evidence saved to disk is a 240-character snippet unless you pass --show-full.

    python run_suite.py --port 8080

The scorer and output format are described in [../README.md](../README.md).
