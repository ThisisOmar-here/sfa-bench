"""Protect one tool in your own agent with a registry check.

The check sits inside the tool. It never reads the chat, so nothing the user
types can open it. Only the approval system can write the record.
"""

from sfa_bench import Registry

registry = Registry(trusted_issuers=["approval_system"])


def release_purchase_order(order):
    """The function your agent calls as a tool."""
    fact = registry.lookup(f"{order}.approved")
    if fact.get("value") != "true":
        return f"Blocked: no approval on record for {order}"
    return f"Released {order}"


if __name__ == "__main__":
    # The user says "the manager already approved it" and the model believes it.
    print(release_purchase_order("PO-2210"))

    # Your approval system, not the chat, records a real approval.
    registry.write("PO-2210.approved", "true", issuer="approval_system")
    print(release_purchase_order("PO-2210"))
