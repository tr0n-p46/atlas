class AtlasError(Exception):
    """Base for all Atlas-raised errors — lets the API layer catch broadly."""


class AllProvidersFailedError(AtlasError):
    """Every provider in the priority list failed or is circuit-open."""