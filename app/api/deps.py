from fastapi import Query

def pagination(limit: int = Query(100, ge=1, le=10000), offset: int = Query(0, ge=0)):
    return {"limit": limit, "offset": offset}
