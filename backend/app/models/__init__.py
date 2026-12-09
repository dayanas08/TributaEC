"""Registered ORM models."""
from app.models.base import Base
from app.models.identity import Usuario, Contribuyente, Acceso, Sesion, Autorizacion

__all__ = ["Base", "Usuario", "Contribuyente", "Acceso", "Sesion", "Autorizacion"]
