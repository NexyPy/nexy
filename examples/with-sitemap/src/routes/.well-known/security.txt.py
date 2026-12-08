from fastapi.responses import PlainTextResponse


async def GET() -> PlainTextResponse:
    return PlainTextResponse("Contact: mailto:security@crumb.example\n")
