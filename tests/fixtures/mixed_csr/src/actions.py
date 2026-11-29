from nexy.decorators import Action


@Action
async def ping() -> str:
    return "pong"
