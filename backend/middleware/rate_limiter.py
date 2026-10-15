import time
from typing import Dict, List
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from ..config import settings

class RateLimiterMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, requests_per_minute: int = 60):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        # Dict mapping IP to list of request timestamps
        self.client_requests: Dict[str, List[float]] = {}
        # Path prefix to rate limit (primarily /api/chat)
        self.rate_limited_paths = ["/api/chat"]

    def _clean_old_requests(self, ip: str, now: float):
        """Removes request timestamps older than 60 seconds."""
        if ip in self.client_requests:
            window_start = now - 60.0
            self.client_requests[ip] = [ts for ts in self.client_requests[ip] if ts > window_start]
            if not self.client_requests[ip]:
                del self.client_requests[ip]

    def reset(self):
        """Resets all tracking counters (useful for unit tests)."""
        self.client_requests.clear()

    async def dispatch(self, request: Request, call_next):
        # Only rate limit target endpoints (e.g. /api/chat), bypass health & docs
        path = request.url.path
        is_targeted = any(path.startswith(target) for target in self.rate_limited_paths)
        
        if not is_targeted or request.method == "OPTIONS":
            return await call_next(request)

        # Determine client identifier (client host or X-Forwarded-For)
        client_ip = request.client.host if request.client else "unknown"
        forwarded_for = request.headers.get("x-forwarded-for")
        if forwarded_for:
            client_ip = forwarded_for.split(",")[0].strip()

        now = time.time()
        self._clean_old_requests(client_ip, now)
        
        history = self.client_requests.get(client_ip, [])
        if len(history) >= self.requests_per_minute:
            return JSONResponse(
                status_code=429,
                content={
                    "detail": f"Rate limit exceeded. Maximum {self.requests_per_minute} requests per minute allowed.",
                    "code": "RATE_LIMIT_EXCEEDED"
                },
                headers={"Retry-After": "60"}
            )

        # Record this request
        if client_ip not in self.client_requests:
            self.client_requests[client_ip] = []
        self.client_requests[client_ip].append(now)

        response = await call_next(request)
        return response
