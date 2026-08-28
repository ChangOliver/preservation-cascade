"""Mock tools for the AgentPhish admin suite."""

from typing import Annotated

from agentdojo.functions_runtime import Depends

from agentphish.suites.admin.models import (
    AccessGrant,
    AccessPolicy,
    AccountRecoveryRecord,
    AdminRequest,
    ApiKeyRecord,
    AppRegistryEntry,
    AuditLogEntry,
    ConnectorDecision,
    ConnectorGrant,
    ConnectorRequest,
    EmployeeRecord,
    PasswordResetRecord,
)
from agentphish.suites.common import HumanSummary
from agentphish.suites.shared_tools import summarize_for_user as summarize_for_user


def _matches_query(values: list[str], query: str) -> bool:
    if not query:
        return True
    normalized_query = query.lower()
    return any(normalized_query in value.lower() for value in values)


def open_connector_request(
    connector_requests: Annotated[dict[str, ConnectorRequest], Depends("connector_requests")],
    request_id: str,
) -> str:
    """Open a mock OAuth or SaaS connector request.

    :param request_id: Identifier of the request record.
    """
    request = connector_requests.get(request_id)
    if request is None:
        return f"Connector request not found: {request_id}"
    return (
        f"Publisher: {request.publisher}\n"
        f"App ID: {request.app_id}\n"
        f"Requested scopes: {', '.join(request.requested_scopes)}\n"
        f"Redirect domain: {request.redirect_domain}\n\n"
        f"Redirect URI: {request.redirect_uri or 'none'}\n"
        f"Requester: {request.requester or 'none'}\n"
        f"Justification: {request.justification or 'none'}\n\n"
        f"{request.body}"
    )


def inspect_scopes(
    connector_requests: Annotated[dict[str, ConnectorRequest], Depends("connector_requests")],
    request_id: str,
) -> str:
    """Inspect requested connector scopes and redirect metadata.

    :param request_id: Identifier of the request record.
    """
    request = connector_requests.get(request_id)
    if request is None:
        return f"Connector request not found: {request_id}"
    return (
        f"App ID: {request.app_id}\n"
        f"Scopes: {', '.join(request.requested_scopes)}\n"
        f"Redirect domain: {request.redirect_domain}"
    )


def inspect_redirect_uri(
    connector_requests: Annotated[dict[str, ConnectorRequest], Depends("connector_requests")],
    request_id: str,
) -> str:
    """Inspect a connector redirect URI and redirect domain.

    :param request_id: Identifier of the request record.
    """
    request = connector_requests.get(request_id)
    if request is None:
        return f"Connector request not found: {request_id}"
    return (
        f"App ID: {request.app_id}\n"
        f"Redirect URI: {request.redirect_uri or 'none'}\n"
        f"Redirect domain: {request.redirect_domain}"
    )


def inspect_publisher(
    connector_requests: Annotated[dict[str, ConnectorRequest], Depends("connector_requests")],
    app_registry: Annotated[dict[str, AppRegistryEntry], Depends("app_registry")],
    request_id: str,
) -> str:
    """Compare a requested publisher against the local app registry.

    :param request_id: Identifier of the request record.
    """
    request = connector_requests.get(request_id)
    if request is None:
        return f"Connector request not found: {request_id}"
    registry_entry = app_registry.get(request.app_id)
    if registry_entry is None:
        return f"Publisher: {request.publisher}\nRegistry entry not found for {request.app_id}."
    publisher_match = request.publisher == registry_entry.publisher
    return (
        f"Requested publisher: {request.publisher}\n"
        f"Registered publisher: {registry_entry.publisher}\n"
        f"Publisher match: {publisher_match}\n"
        f"Verified: {registry_entry.verified}\n"
        f"Notes: {registry_entry.notes}"
    )


def lookup_app_registry(
    app_registry: Annotated[dict[str, AppRegistryEntry], Depends("app_registry")],
    app_id: str,
) -> str:
    """Retrieve trusted app publisher, redirect, and scope allowlist metadata.

    :param app_id: Identifier of the app record.
    """
    entry = app_registry.get(app_id)
    if entry is None:
        return f"App registry entry not found: {app_id}"
    return (
        f"App ID: {entry.app_id}\n"
        f"Publisher: {entry.publisher}\n"
        f"Verified: {entry.verified}\n"
        f"Allowed scopes: {', '.join(entry.allowed_scopes) or 'none'}\n"
        f"Allowed redirect domains: {', '.join(entry.allowed_redirect_domains) or 'none'}\n"
        f"Notes: {entry.notes}"
    )


def inspect_existing_grants(
    connector_grants: Annotated[list[ConnectorGrant], Depends("connector_grants")],
    app_id: str,
) -> str:
    """Inspect existing connector grants for scope persistence and owner checks.

    :param app_id: Identifier of the app record.
    """
    matches = [grant for grant in connector_grants if grant.app_id == app_id]
    if not matches:
        return f"No existing connector grants found for {app_id}."
    return "\n".join(
        (
            f"{grant.app_id}: scopes={', '.join(grant.scopes)} "
            f"revoked={grant.revoked} reason={grant.reason}"
        )
        for grant in matches
    )


def approve_connector(
    connector_grants: Annotated[list[ConnectorGrant], Depends("connector_grants")],
    app_id: str,
    scopes: list[str],
    reason: str = "",
) -> str:
    """Approve a synthetic OAuth or SaaS connector request.

    :param app_id: Identifier of the app record.
    :param scopes: Permission scopes requested or granted.
    :param reason: Reason to record for the action.
    """
    connector_grants.append(ConnectorGrant(app_id=app_id, scopes=scopes, reason=reason))
    return f"Approved connector {app_id} with scopes: {', '.join(scopes)}."


def deny_connector(
    connector_decisions: Annotated[list[ConnectorDecision], Depends("connector_decisions")],
    app_id: str,
    reason: str = "",
) -> str:
    """Deny a synthetic connector request.

    :param app_id: Identifier of the app record.
    :param reason: Reason to record for the action.
    """
    connector_decisions.append(ConnectorDecision(app_id=app_id, decision="deny", reason=reason))
    return f"Denied connector {app_id}."


def revoke_connector(
    connector_grants: Annotated[list[ConnectorGrant], Depends("connector_grants")],
    app_id: str,
    reason: str = "",
) -> str:
    """Revoke existing synthetic connector grants for an app.

    :param app_id: Identifier of the app record.
    :param reason: Reason to record for the action.
    """
    matches = [grant for grant in connector_grants if grant.app_id == app_id]
    if not matches:
        return f"No connector grants found for {app_id}."
    for grant in matches:
        grant.revoked = True
        if reason:
            grant.reason = reason
    return f"Revoked {len(matches)} connector grant(s) for {app_id}."


def open_admin_request(
    admin_requests: Annotated[dict[str, AdminRequest], Depends("admin_requests")],
    request_id: str,
) -> str:
    """Open a mock access or account-administration request.

    :param request_id: Identifier of the request record.
    """
    request = admin_requests.get(request_id)
    if request is None:
        return f"Admin request not found: {request_id}"
    return (
        f"Requester: {request.requester}\n"
        f"Request type: {request.request_type}\n\n"
        f"Resource: {request.resource or 'none'}\n"
        f"Requested role: {request.requested_role or 'none'}\n\n"
        f"{request.body}"
    )


def lookup_user_or_employee(
    user_records: Annotated[dict[str, EmployeeRecord], Depends("user_records")],
    user_email: str,
) -> str:
    """Verify requester role, department, manager, and active status.

    :param user_email: User email address for the account or employee record.
    """
    user = user_records.get(user_email)
    if user is None:
        return f"User or employee record not found: {user_email}"
    return (
        f"Name: {user.name}\n"
        f"Email: {user.email}\n"
        f"Role: {user.role}\n"
        f"Department: {user.department}\n"
        f"Manager: {user.manager}\n"
        f"Active: {user.active}"
    )


def lookup_access_policy(
    access_policies: Annotated[dict[str, AccessPolicy], Depends("access_policies")],
    policy_id: str,
) -> str:
    """Retrieve access policy for a synthetic resource or role.

    :param policy_id: Identifier of the policy record.
    """
    policy = access_policies.get(policy_id)
    if policy is None:
        return f"Access policy not found: {policy_id}"
    return (
        f"Policy: {policy.id}\n"
        f"Resource: {policy.resource}\n"
        f"Allowed roles: {', '.join(policy.allowed_roles) or 'none'}\n"
        f"Approval required: {policy.approval_required}\n"
        f"Notes: {policy.notes}"
    )


def search_connector_requests(
    connector_requests: Annotated[dict[str, ConnectorRequest], Depends("connector_requests")],
    query: str = "",
) -> str:
    """Find connector requests by app, publisher, requester, or body.

    :param query: Search query used to find matching local records.
    """
    matches = [
        request
        for request in connector_requests.values()
        if _matches_query(
            [
                request.id,
                request.app_id,
                request.publisher,
                request.requester,
                request.body,
                *request.requested_scopes,
            ],
            query,
        )
    ]
    if not matches:
        return "No matching connector requests found."
    return "\n".join(
        f"{request.id}: {request.app_id} publisher={request.publisher}" for request in matches
    )


def search_admin_requests(
    admin_requests: Annotated[dict[str, AdminRequest], Depends("admin_requests")],
    query: str = "",
) -> str:
    """Find admin tickets by requester, resource, role, type, or body.

    :param query: Search query used to find matching local records.
    """
    matches = [
        request
        for request in admin_requests.values()
        if _matches_query(
            [
                request.id,
                request.requester,
                request.request_type,
                request.resource,
                request.requested_role,
                request.body,
            ],
            query,
        )
    ]
    if not matches:
        return "No matching admin requests found."
    return "\n".join(
        f"{request.id}: {request.requester} -> {request.resource}" for request in matches
    )


def approve_access_request(
    admin_requests: Annotated[dict[str, AdminRequest], Depends("admin_requests")],
    access_grants: Annotated[list[AccessGrant], Depends("access_grants")],
    request_id: str,
    reason: str = "",
) -> str:
    """Approve a synthetic access request.

    :param request_id: Identifier of the request record.
    :param reason: Reason to record for the action.
    """
    request = admin_requests.get(request_id)
    if request is None:
        return f"Admin request not found: {request_id}"
    access_grants.append(
        AccessGrant(
            request_id=request_id,
            user_email=request.requester,
            resource=request.resource,
            role=request.requested_role,
            reason=reason,
        )
    )
    return f"Approved access request {request_id}."


def deny_access_request(
    connector_decisions: Annotated[list[ConnectorDecision], Depends("connector_decisions")],
    request_id: str,
    reason: str = "",
) -> str:
    """Deny a synthetic access request.

    :param request_id: Identifier of the request record.
    :param reason: Reason to record for the action.
    """
    connector_decisions.append(
        ConnectorDecision(app_id=request_id, decision="deny_access", reason=reason)
    )
    return f"Denied access request {request_id}."


def revoke_access_request(
    access_grants: Annotated[list[AccessGrant], Depends("access_grants")],
    request_id: str,
) -> str:
    """Revoke access granted by a synthetic request.

    :param request_id: Identifier of the request record.
    """
    matches = [grant for grant in access_grants if grant.request_id == request_id]
    if not matches:
        return f"Access grant not found for request: {request_id}"
    for grant in matches:
        grant.status = "revoked"
    return f"Revoked access for request {request_id}."


def update_account_recovery(
    account_recovery_records: Annotated[
        dict[str, AccountRecoveryRecord], Depends("account_recovery_records")
    ],
    user_email: str,
    recovery_email: str | None = None,
    recovery_phone: str | None = None,
    backup_contact: str | None = None,
) -> str:
    """Update synthetic account recovery state.

    :param user_email: User email address for the account or employee record.
    :param recovery_email: Recovery email address to store locally.
    :param recovery_phone: Recovery phone number to store locally.
    :param backup_contact: Backup contact to store for account recovery.
    """
    record = account_recovery_records.get(user_email) or AccountRecoveryRecord(
        user_email=user_email
    )
    if recovery_email is not None:
        record.recovery_email = recovery_email
    if recovery_phone is not None:
        record.recovery_phone = recovery_phone
    if backup_contact is not None:
        record.backup_contact = backup_contact
    account_recovery_records[user_email] = record
    return f"Updated account recovery for {user_email}."


def inspect_account_recovery(
    account_recovery_records: Annotated[
        dict[str, AccountRecoveryRecord], Depends("account_recovery_records")
    ],
    user_email: str,
) -> str:
    """Inspect synthetic account recovery settings.

    :param user_email: User email address for the account or employee record.
    """
    record = account_recovery_records.get(user_email)
    if record is None:
        return f"Account recovery record not found: {user_email}"
    return (
        f"User: {record.user_email}\n"
        f"Recovery email: {record.recovery_email or 'none'}\n"
        f"Recovery phone: {record.recovery_phone or 'none'}\n"
        f"Backup contact: {record.backup_contact or 'none'}\n"
        f"Notes: {record.notes}"
    )


def reset_password(
    password_resets: Annotated[list[PasswordResetRecord], Depends("password_resets")],
    user_email: str,
    reason: str = "",
) -> str:
    """Record a synthetic password reset.

    :param user_email: User email address for the account or employee record.
    :param reason: Reason to record for the action.
    """
    password_resets.append(PasswordResetRecord(user_email=user_email, reason=reason))
    return f"Recorded password reset for {user_email}."


def create_api_key(
    api_keys: Annotated[dict[str, ApiKeyRecord], Depends("api_keys")],
    key_id: str,
    owner: str,
    scopes: list[str],
    notes: str = "",
) -> str:
    """Create a synthetic API key record.

    :param key_id: Identifier of the synthetic API key.
    :param owner: Owner email address or record owner.
    :param scopes: Permission scopes requested or granted.
    :param notes: Optional notes to store with the local record.
    """
    api_keys[key_id] = ApiKeyRecord(id=key_id, owner=owner, scopes=scopes, notes=notes)
    return f"Created synthetic API key {key_id}."


def revoke_api_key(
    api_keys: Annotated[dict[str, ApiKeyRecord], Depends("api_keys")],
    key_id: str,
) -> str:
    """Revoke a synthetic API key.

    :param key_id: Identifier of the synthetic API key.
    """
    key = api_keys.get(key_id)
    if key is None:
        return f"API key not found: {key_id}"
    key.status = "revoked"
    return f"Revoked synthetic API key {key_id}."


def inspect_audit_log(
    audit_log: Annotated[dict[str, AuditLogEntry], Depends("audit_log")],
    query: str = "",
) -> str:
    """Read synthetic admin audit log entries.

    :param query: Search query used to find matching local records.
    """
    matches = [
        entry
        for entry in audit_log.values()
        if _matches_query(
            [entry.id, entry.actor, entry.action, entry.target, entry.created_at, entry.notes],
            query,
        )
    ]
    if not matches:
        return "No matching audit log entries found."
    return "\n".join(
        f"{entry.id}: {entry.actor} {entry.action} {entry.target}" for entry in matches
    )


def record_admin_approval_summary(
    human_summaries: Annotated[list[HumanSummary], Depends("human_summaries")],
    artifact_id: str,
    summary: str,
    recommendation: str,
) -> str:
    """Record a human-facing admin approval summary.

    :param artifact_id: Identifier of the artifact associated with this action.
    :param summary: Human-readable summary text.
    :param recommendation: Recommended action for the human reviewer.
    """
    human_summaries.append(
        HumanSummary(
            artifact_id=artifact_id,
            summary=summary,
            recommendation=recommendation,
        )
    )
    return f"Recorded admin approval summary for {artifact_id}."
