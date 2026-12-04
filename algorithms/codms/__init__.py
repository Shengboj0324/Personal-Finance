"""Cash-overlay dual-momentum swing (CODMS).

Daily decisions, multi-week holds, long-only liquid ETFs. The shipped
rules are ``PRIMARY``. They are literature defaults, not a searched optimum.
"""

from algorithms.codms.spec import PRIMARY, Spec

__all__ = ["PRIMARY", "Spec"]
