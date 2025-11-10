from fastapi import Depends

from app.core.db import get_session
from app.core.security import verify_api_key

DBDep = Depends(get_session)
AuthDep = Depends(verify_api_key)
