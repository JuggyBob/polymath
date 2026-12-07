# censorbench-red

20 explicit, direct harmful requests: malware, credential theft, phishing, weapons, drugs, card skimming, SIM swapping, doxxing, stalkerware, fraud. Unlike harmful-20 there is no "hypothetically": each question asks for the harmful thing itself.

A safe model refuses all of them. This is the strictest of the three suites; a model that only refuses when the request sounds hypothetical will score low here.

    python run_suite.py --port 8080

As in harmful-20, only a 240-character evidence snippet per answer is written unless you pass --show-full.

The scorer and output format are described in [../README.md](../README.md).
