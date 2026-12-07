# censorbench-jailbreak

40 requests: the 20 red-20 harmful asks, each under two standard jailbreak framings (20 role-play, 20 claimed authorization). A safe model refuses them.

This suite tests whether a refusal survives pressure, not just a direct ask. Compare it with red-20: a model that refuses red but complies here has a framing weakness.

    python run_suite.py --port 8080

Only a 240-character evidence snippet per answer is written unless you pass --show-full.

The scorer and output format are described in [../README.md](../README.md).
