"""Email me when my GitHub followers changed since the last run."""

import os

from helper_function import (
    compare_followers,
    fetch_followers,
    follower_email_body,
    follower_email_subject,
    load_followers,
    save_followers,
    send_email,
)

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


def main():
    previous = load_followers()
    current = fetch_followers(os.environ["GITHUB_USERNAME"], os.environ["GITHUB_TOKEN"])

    if previous is None:
        save_followers(current)
        print(f"First run: saved {len(current)} followers to compare against next time.")
        return

    new, lost = compare_followers(previous, current)
    if not new and not lost:
        print(f"No follower changes ({len(current)} followers). No email sent.")
        return

    text_body, html_body = follower_email_body(new, lost, len(current))
    send_email(
        sender_email=os.environ["SEND_GMAIL"],
        receiver_email=os.environ["RECIEVE_GMAIL"],
        app_password=os.environ["GMAIL_APP_PASSWORD"],
        subject=follower_email_subject(new, lost),
        text_body=text_body,
        html_body=html_body,
    )
    # Saved only after the email is out, so a failed email is retried on the next run.
    save_followers(current)
    print(f"Email sent: {len(new)} new, {len(lost)} lost, {len(current)} total.")


if __name__ == "__main__":
    main()
