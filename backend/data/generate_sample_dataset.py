"""
Generates a synthetic spam/ham dataset so the whole pipeline (training +
inference) can be run locally with zero downloads. Swap this out for the
real SpamAssassin + SMS Spam Collection CSVs from Kaggle when you're ready:

  https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset
  https://www.kaggle.com/datasets/beatoa/spamassassin-public-corpus

Just drop the real files in backend/data/raw/ as `emails.csv` with columns
`label,text` (label = 'spam' | 'ham') and skip this script.
"""
import csv
import random
import os

random.seed(42)

SPAM_TEMPLATES = [
    "CONGRATULATIONS! You've WON a ${amount} prize! Click here NOW to claim: {url}",
    "URGENT: Your account will be suspended. Verify your password immediately at {url}",
    "Make ${amount} a day working from home! No experience needed! Sign up: {url}",
    "FREE VIAGRA and CIALIS! Limited time offer, order now at {url}",
    "You have been selected for a FREE iPhone! Claim your prize before it expires: {url}",
    "Hot singles in your area want to meet you tonight! Click {url}",
    "LOWEST MORTGAGE RATES GUARANTEED! Refinance now and save ${amount}: {url}",
    "Dear winner, your email won our lottery of ${amount}. Send your bank details to claim.",
    "Nigerian prince needs your help transferring ${amount}. Reply for details.",
    "ACT NOW!!! Limited stock of weight loss pills, lose 10kg in a week! {url}",
    "Your PayPal account has been limited. Confirm your identity here: {url}",
    "Get rich quick with crypto! Guaranteed 500% returns, invest today: {url}",
    "CLICK HERE to unsubscribe or WIN a free cruise to the Bahamas: {url}",
    "Your package could not be delivered. Pay a ${amount} fee to reschedule: {url}",
    "Exclusive offer just for you: 90% off all products, today only! {url}",
]

HAM_TEMPLATES = [
    "Hey, are we still on for lunch tomorrow at noon?",
    "Please find attached the quarterly report for your review.",
    "Can you send me the meeting notes from yesterday's call?",
    "Reminder: the project deadline is next Friday.",
    "Thanks for your help with the presentation, it went really well.",
    "I'll be out of office next week, please contact my manager for anything urgent.",
    "Let's schedule a call to discuss the budget for next quarter.",
    "The invoice for last month's services is attached, let me know if you have questions.",
    "Happy birthday! Hope you have a wonderful day.",
    "Can you review the pull request I opened this morning?",
    "Just checking in to see how the migration is going.",
    "Here are the notes from today's stand-up meeting.",
    "Looking forward to seeing you at the conference next month.",
    "Please confirm your availability for the interview on Thursday.",
    "Attached is the updated contract, please sign and return by Friday.",
]

URLS = ["http://bit.ly/xk29a", "http://tinyurl.com/free-cash", "http://192.168.1.1/verify",
        "http://claim-prize-now.info", "http://secure-paypal-login.com"]


def make_row(is_spam: bool):
    if is_spam:
        t = random.choice(SPAM_TEMPLATES)
        text = t.format(amount=random.choice([500, 1000, 5000, 10000]), url=random.choice(URLS))
        return "spam", text
    else:
        text = random.choice(HAM_TEMPLATES)
        return "ham", text


def main(n_per_class=400):
    out_dir = os.path.join(os.path.dirname(__file__), "raw")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "emails.csv")
    rows = []
    for _ in range(n_per_class):
        rows.append(make_row(True))
        rows.append(make_row(False))
    random.shuffle(rows)
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["label", "text"])
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {out_path}")


if __name__ == "__main__":
    main()
