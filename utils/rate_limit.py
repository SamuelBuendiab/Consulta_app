import time
import threading
from functools import wraps
from fastapi import HTTPException, Request

# Diccionarios globales para locks y timestamps por usuario
_locks = {}
_ultimo_request = {}

def rate_limit(seconds: float = 3):
    """
    Decorador para limitar llamadas de un mismo usuario.
    - seconds: tiempo mínimo entre requests
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Busca el objeto Request en args o kwargs
            request: Request = None
            for arg in args:
                if isinstance(arg, Request):
                    request = arg
                    break
            if not request:
                request = kwargs.get("request")
            if not request:
                raise RuntimeError("El decorador rate_limit requiere que el endpoint reciba 'request: Request'")

            # Identificador único del usuario
            user = request.session.get("user", {}).get("username", "anonimo")
            key = f"{func.__name__}:{user}"

            # Lock por usuario
            if key not in _locks:
                _locks[key] = threading.Lock()
            lock = _locks[key]

            # Rate limiting
            ahora = time.time()
            if key in _ultimo_request:
                delta = ahora - _ultimo_request[key]
                if delta < seconds:
                    raise HTTPException(status_code=429, detail=f"Espera {seconds:.1f}s antes de intentar de nuevo")
            _ultimo_request[key] = ahora

            # Bloquea mientras se ejecuta la función
            if not lock.acquire(blocking=False):
                raise HTTPException(status_code=429, detail="Procesando, espera a que termine la operación")

            try:
                return await func(*args, **kwargs) if callable(getattr(func, "__await__", None)) else func(*args, **kwargs)
            finally:
                lock.release()

        return wrapper
    return decorator
