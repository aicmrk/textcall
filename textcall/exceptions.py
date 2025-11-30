from __future__ import annotations


class TextCallException(Exception):
    """Base exception for TextCall."""


class SecurityException(TextCallException):
    """Raised when an output violates the registry whitelist."""


class ParseException(TextCallException):
    """Raised when parsing a filled template fails."""


class RegistryException(TextCallException):
    """Raised when registry configuration is invalid."""
