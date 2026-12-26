"""Email me when my GitHub followers changed since the last run."""

import json
import os
import smtplib
import ssl
from email.message import EmailMessage

import requests

FOLLOWERS_FILE = "followers.json"


def load_followers() -> dict[str, str] | None:
    """Followers saved by the last run as {login: profile_url}, or None if there was no run yet."""
    if not os.path.exists(FOLLOWERS_FILE):
        return None
    with open(FOLLOWERS_FILE, "r") as f:
        return json.load(f)


def save_followers(followers: dict[str, str]) -> None:
    with open(FOLLOWERS_FILE, "w") as f:
        json.dump(followers, f, indent=4)
        f.write("\n")


def fetch_followers(username: str, token: str) -> dict[str, str]:
    """
    Current followers from the GitHub API as {login: profile_url}.
    Raises on any API error, so a failed check is never mistaken for "no followers".
    """
    followers = {}
    page = 1
    while True:
        response = requests.get(
            f"https://api.github.com/users/{username}/followers",
            headers={
                "Authorization": f"token {token}",
                "Accept": "application/vnd.github.v3+json",
            },
            params={"per_page": 100, "page": page},
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()
        if not data:
            return followers
        followers.update({follower["login"]: follower["html_url"] for follower in data})
        page += 1


def compare_followers(
    previous: dict[str, str], current: dict[str, str]
) -> tuple[dict[str, str], dict[str, str]]:
    """Return (new, lost) followers since the last run."""
    new = {login: url for login, url in current.items() if login not in previous}
    lost = {login: url for login, url in previous.items() if login not in current}
    return new, lost


def follower_email_subject(new: dict[str, str], lost: dict[str, str]) -> str:
    if new and lost:
        return f"Ching Chang +{len(new)} · Womp Womp -{len(lost)} GitHub Followers"
    if new:
        return f"Ching Chang! {len(new)} New GitHub Follower{'s' if len(new) != 1 else ''}"
    return f"Womp Womp... {len(lost)} Lost GitHub Follower{'s' if len(lost) != 1 else ''}"


def follower_email_body(
    new: dict[str, str], lost: dict[str, str], total: int
) -> tuple[str, str]:
    """Return the email body as (plain text, HTML)."""
    sections = []
    if new:
        sections.append((
            "💰 Ching Chang! New GitHub Followers",
            f"The register just rang — {len(new)} new follower(s) just walked in:",
            new,
        ))
    if lost:
        sections.append((
            "👋 Womp Womp... Lost GitHub Followers",
            f"The sad trombone played — {len(lost)} follower(s) slipped away:",
            lost,
        ))

    text = [f"Current GitHub follower count: {total}"]
    html = [f"<p>Current GitHub follower count: <strong>{total}</strong></p>"]
    for title, intro, followers in sections:
        text += ["", title, intro]
        text += [f"- {login}: {url}" for login, url in followers.items()]
        items = "".join(
            f'<li><a href="{url}" target="_blank"><strong>{login}</strong></a></li>'
            for login, url in followers.items()
        )
        html.append(f"<h2>{title}</h2><p>{intro}</p><ul>{items}</ul>")

    html_body = f"""
    <html>
      <body style="font-family: Arial, sans-serif;">
        {"".join(html)}
        <hr />
        <p style="color: #777; font-size: 12px;">
          Sent automatically by your GitHub follower notifier.
        </p>
      </body>
    </html>
    """
    return "\n".join(text), html_body


def send_email(
    sender_email: str,
    receiver_email: str,
    app_password: str,
    subject: str,
    text_body: str,
    html_body: str,
) -> None:
    msg = EmailMessage()
    msg["From"] = sender_email
    msg["To"] = receiver_email
    msg["Subject"] = subject
    msg.set_content(text_body)
    msg.add_alternative(html_body, subtype="html")

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(sender_email, app_password)
        server.send_message(msg)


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
