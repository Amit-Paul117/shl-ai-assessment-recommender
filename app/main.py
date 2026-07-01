from fastapi import FastAPI
from models.schemas import ChatRequest, ChatResponse
from agent.recommender import recommend

app = FastAPI(
    title="SHL AI Assessment Recommender",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to SHL AI Assessment Recommender"
    }


@app.get("/health")
def health():
    return {
        "status": "ok"
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """
    Main chatbot endpoint.
    """

    if not request.messages:
        return ChatResponse(
            reply="Please send a message.",
            recommendations=[],
            end_of_conversation=False
        )

    if not any(msg.role.lower().strip() == "user" for msg in request.messages):
        return ChatResponse(
            reply="Please send a user message.",
            recommendations=[],
            end_of_conversation=False
        )

    result = recommend(request.messages)

    return ChatResponse(**result)