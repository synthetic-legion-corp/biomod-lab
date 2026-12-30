"""Typed errors for BioMod Lab open-core."""

class BioModLabError(ValueError):
    """Base error."""

class IRValidationError(BioModLabError):
    """Protocol does not conform to BioMod IR v1."""
