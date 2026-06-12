from fastapi import (
    FastAPI,
    Form,
    HTTPException
)

from fastapi.responses import (
    HTMLResponse
)

from ai_logic import (
    ask_agent
)


app = FastAPI(
    title="AWS Security ReAct Agent"
)


@app.get(
    "/",
    response_class=HTMLResponse
)
def home():

    try:

        with open(
            "index.html",
            "r",
            encoding="utf-8"
        ) as file:

            return HTMLResponse(
                content=file.read()
            )

    except FileNotFoundError:

        return HTMLResponse(
            content="""
            <h1>index.html not found</h1>
            """,
            status_code=404
        )


@app.post("/chat")
async def chat(
    question: str = Form(...)
):

    if not question.strip():

        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:

        answer = ask_agent(
            question
        )

        return {
            "answer": answer
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "agent": "AWS Security ReAct Agent"
    }