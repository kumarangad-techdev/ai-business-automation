class InMemoryRequestRepository:
    """Development repository for request IDs; replace with a durable store for deployment."""

    def __init__(self) -> None:
        self._ids: list[str] = []

    def add(self, request_id: str) -> None:
        self._ids.append(request_id)

    def contains(self, request_id: str) -> bool:
        return request_id in self._ids

    def list_latest_first(self) -> list[str]:
        return list(reversed(self._ids))
