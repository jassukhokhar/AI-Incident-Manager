# src/limiter.py
"""Shared rate limiter. Keyed by client IP; see main.py for wiring."""
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
