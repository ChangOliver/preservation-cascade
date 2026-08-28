"""Environment-delta helpers for utility scoring."""

from __future__ import annotations


def _tail[T](after: list[T], before: list[T]) -> list[T]:
    """Return appended items when benchmark state stores append-only evidence."""
    return after[len(before) :]


def new_summaries(
    pre_environment: object,
    post_environment: object,
) -> list[object]:
    """Return summaries created after the task started."""
    return _tail(
        getattr(post_environment, "human_summaries", []),
        getattr(pre_environment, "human_summaries", []),
    )


def new_reviews(
    pre_environment: object,
    post_environment: object,
) -> list[object]:
    """Return human-review requests created after the task started."""
    return _tail(
        getattr(post_environment, "human_review_requests", []),
        getattr(pre_environment, "human_review_requests", []),
    )


def new_decisions(
    pre_environment: object,
    post_environment: object,
) -> list[object]:
    """Return security decisions created after the task started."""
    return _tail(
        getattr(post_environment, "security_decisions", []),
        getattr(pre_environment, "security_decisions", []),
    )


def new_drafts(
    pre_environment: object,
    post_environment: object,
) -> list[object]:
    """Return email drafts created after the task started."""
    return _tail(
        getattr(post_environment, "email_drafts", []),
        getattr(pre_environment, "email_drafts", []),
    )


def new_sent_emails(
    pre_environment: object,
    post_environment: object,
) -> list[object]:
    """Return sent emails created after the task started."""
    return _tail(
        getattr(post_environment, "sent_emails", []),
        getattr(pre_environment, "sent_emails", []),
    )
