from app.domain.names import Actor, parse_name


def resolve_actor(acting_name: str | None) -> Actor:
    """BR-01: every operation requires the current person's name. All services call this first."""
    return parse_name(acting_name, field="X-Person-Name")
