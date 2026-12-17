# QueuePilot
An offline NLP experiment for IT service desks. Open **QueuePilot.html** in a modern browser. No installation, account or external API is needed.

### Walkthrough
1. Route “Monitor flickers after login”. At 50%, the request goes to review. The highest score is for Access, even though the problem is hardware.
2. Lower the threshold to 30% and filter by Misrouted. Both errors are now visible. Try “wifi keeps dropping” as a clearer request.
3. Raise the threshold to 70%. The team now reviews 26 of 48 requests. Discuss whether the extra work is justified.

### Evaluation and recommendation
The two files contain manually composed synthetic English phrases across Access, Hardware, Network and Software. pandas removes duplicate normalized text. TF-IDF and logistic regression fit only on 72 training examples. With forced classification, 46 of 48 held-out examples are correct (macro F1 0.958). At 50%, 37 are correctly routed, 11 go to review and none are misrouted. This is an exploratory comparison on a small balanced set with similar wording across splits. The scores are uncalibrated. An unseen or mixed issue can still get a high score.

Start with suggestions only. Before automating, agree on misrouting costs with team leads, test on approved de-identified data, separate related incidents, tune a cutoff on validation data and evaluate on a later untouched sample. Track overrides per team. Basic text normalization does not remove all personal information. Use fictional tickets only.

### Reproduce
Use Python 3.12 and JDK 17+ in the extracted directory. Activate a virtual environment and run

```sh
python -m pip install -r requirements.txt
python model.py
python -m unittest
python -m uvicorn api:app
```

In another terminal in the same folder run `java TicketClient.java`. It sends each line in batch.txt as JSON to POST /route on localhost. Interactive API docs are at http://127.0.0.1:8000/docs. The team field controls routing. Ignore the suggestion when team is Review.

The browser uses the exported vocabulary, IDF weights, coefficients and intercepts from model.py. Edit dashboard.template and rerun model.py to regenerate the demo. The dashboard assumes the included 48-ticket test set. This AI-assisted prototype has no production integrations.
