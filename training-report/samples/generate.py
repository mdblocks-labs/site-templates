"""Writes history.csv and predictions.csv: an invented training run of
Ticket router, a made-up model that sorts support tickets into five queues,
and its predictions on 1,500 held-out tickets. Sample data only.

Run from this folder: python3 generate.py
"""
import csv
import math
import random

random.seed(19)
EPOCHS = 30
CLASSES = {
    # queue: (share of tickets, recall the model reaches, the queue it confuses it with)
    "Billing": (0.27, 0.93, "Account access"),
    "Bug report": (0.24, 0.88, "How-to"),
    "How-to": (0.22, 0.86, "Bug report"),
    "Account access": (0.15, 0.9, "Billing"),
    "Feature request": (0.12, 0.74, "How-to"),
}
SNIPPETS = {
    "Billing": ["I was charged twice this month", "Can I get an invoice with our VAT number", "Why did my bill go up",
                "Refund for the annual plan please", "Card declined but the payment went through", "Change the billing email"],
    "Bug report": ["Export to CSV hangs at 99%", "The board view is blank after the update", "Search returns nothing for exact names",
                   "Mobile app crashes when I attach a photo", "Dates show a day early in the calendar", "Notifications arrive twice"],
    "How-to": ["How do I share a board with a client", "Where do I set working hours", "Can I import tasks from a spreadsheet",
               "How do I archive a finished project", "Is there a keyboard shortcut for new tasks", "How do I add a custom field"],
    "Account access": ["I can't log in after changing my email", "Two-factor codes stopped working", "Locked out after too many tries",
                       "Transfer ownership of the workspace", "Reset link expired before I used it", "Remove a former employee's access"],
    "Feature request": ["Please add a Gantt view", "Would love dark mode on mobile", "Can tasks repeat every second Tuesday",
                        "Let us colour-code tags", "An API for time entries would help", "Allow comments on attachments"],
}
TAILS = ["", " — urgent", " for our team", " since yesterday", " on the Growth plan", " (third time asking)"]

with open("history.csv", "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["epoch", "train_loss", "val_loss", "train_accuracy", "val_accuracy"])
    for e in range(1, EPOCHS + 1):
        train = 1.45 * math.exp(-e / 6.5) + 0.06 + random.gauss(0, 0.008)
        val = 1.4 * math.exp(-e / 6) + 0.27 + 0.0045 * max(0, e - 17) ** 1.5 + random.gauss(0, 0.012)
        train_acc = 0.985 - 0.62 * math.exp(-e / 5.5) + random.gauss(0, 0.004)
        val_acc = 0.885 - 0.55 * math.exp(-e / 5) - 0.0012 * max(0, e - 17) + random.gauss(0, 0.005)
        out.writerow([e, f"{train:.4f}", f"{val:.4f}", f"{train_acc:.4f}", f"{val_acc:.4f}"])

rows = []
names = list(CLASSES)
for i in range(1500):
    actual = random.choices(names, [c[0] for c in CLASSES.values()])[0]
    _, recall, twin = CLASSES[actual]
    if random.random() < recall:
        predicted, confidence = actual, random.betavariate(9, 1.5)
    else:
        predicted = twin if random.random() < 0.7 else random.choice([n for n in names if n != actual])
        confidence = random.betavariate(3, 2.2)
    text = random.choice(SNIPPETS[actual]) + random.choice(TAILS)
    rows.append([f"T-{20410 + i}", text, actual, predicted, f"{confidence:.3f}"])

with open("predictions.csv", "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["id", "text", "actual", "predicted", "confidence"])
    out.writerows(rows)
print(f"wrote {EPOCHS} epochs and {len(rows)} predictions")
