"""
IITP CET AI — Institutional Chatbot Router (/api/chat)
------------------------------------------------------
This route handles student questions regarding official IIT Patna CET regulations,
admissions criteria, fee structures, academic calendars, and course curricula.

How It Works (RAG Pipeline):
  1. Input Validation: Checks for empty strings, excess length (>1000 chars), and malicious payloads.
  2. Information Retrieval: Searches verified CET documents via retriever_service.
  3. Grounded Synthesis: LLM Service formats retrieved passages as context and generates
     an answer strictly cited with markdown links [Document Title](URL).
  4. Conversation History: Logs both user prompt and assistant response into SQLite.
"""

import uuid
import json
import logging
from fastapi import APIRouter, HTTPException, Depends, Response
from fastapi.responses import StreamingResponse
from ..models.schemas import ChatRequest, ChatResponse, Citation, ErrorResponse
from ..services.retriever import retriever_service
from ..services.llm_service import llm_service
from ..services.cache_service import response_cache, kb_fingerprint_tracker
from ..database import log_chat_message

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["Chatbot"])

@router.get(
    "/chat/cache/stats",
    summary="Get Chat Response Cache Statistics",
    description="Returns current in-memory TTL cache statistics (hits, misses, current size, max capacity, and TTL)."
)
async def get_cache_stats():
    return response_cache.stats()

@router.post(
    "/chat/cache/clear",
    summary="Clear Chat Response Cache",
    description="Flushes all cached responses from memory."
)
async def clear_cache():
    response_cache.clear()
    return {"status": "cleared", "message": "Chat response cache cleared successfully."}

@router.post(
    "/chat",
    response_model=ChatResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid query payload"},
        429: {"model": ErrorResponse, "description": "Rate limit exceeded"}
    },
    summary="Academic Chatbot Query",
    description="Processes an academic or institutional question against the verified IIT Patna CET knowledge base and returns a grounded answer with clickable citations."
)
async def chat_turn(request: ChatRequest, response: Response) -> ChatResponse:
    query = request.query.strip()
    
    # Input validation
    if not query:
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty or only whitespace."
        )
    
    if len(query) > 1000:
        raise HTTPException(
            status_code=400,
            detail="Query exceeds maximum allowed length of 1000 characters."
        )
    
    session_id = request.session_id or f"sess-{uuid.uuid4().hex[:12]}"
    user_msg_id = f"msg-user-{uuid.uuid4().hex[:8]}"
    asst_msg_id = f"msg-asst-{uuid.uuid4().hex[:8]}"

    # Step 0: Check bounded in-memory response cache
    kb_fingerprint = kb_fingerprint_tracker.get_fingerprint()
    cached = response_cache.get(
        query=query,
        kb_fingerprint=kb_fingerprint,
        document_id=request.document_id
    )

    if cached:
        response.headers["X-Cache"] = "HIT"
        is_verified = (cached["confidence"] != "none")

        # Log conversation turn into SQLite with unique IDs (session isolation)
        try:
            log_chat_message(
                message_id=user_msg_id,
                session_id=session_id,
                sender="user",
                content=query,
                citations=None,
                verified=True,
                engine="user"
            )
            log_chat_message(
                message_id=asst_msg_id,
                session_id=session_id,
                sender="assistant",
                content=cached["response"],
                citations=[c.model_dump() for c in cached["citations"]],
                verified=is_verified,
                engine=f"{cached['engine']} (cached)"
            )
        except Exception as e:
            logger.warning(f"Failed to log cached chat turn to SQLite: {e}")

        return ChatResponse(
            response=cached["response"],
            citations=cached["citations"],
            session_id=session_id,
            verified=is_verified,
            confidence=cached["confidence"],
            engine=f"{cached['engine']} (cached)",
            retrieval_count=cached["retrieval_count"]
        )

    # Cache miss: set header and proceed through retrieval and LLM generation
    response.headers["X-Cache"] = "MISS"

    # Step 1: Retrieve relevant sources before generating an answer
    retrieved_chunks, has_sufficient_context = retriever_service.search(
        query=query,
        top_k=4,
        document_id=request.document_id
    )

    # Step 2: Generate grounded answer with clickable source citations
    answer_text, citations, confidence, engine_used = await llm_service.generate_answer(
        query=query,
        retrieved_chunks=retrieved_chunks,
        has_sufficient_context=has_sufficient_context
    )

    is_verified = (confidence != "none")

    # Step 3: Cache verified response for future identical/normalized questions
    if is_verified and answer_text.strip():
        response_cache.set(
            query=query,
            kb_fingerprint=kb_fingerprint,
            response_text=answer_text,
            citations=citations,
            confidence=confidence,
            engine=engine_used,
            retrieval_count=len(retrieved_chunks),
            document_id=request.document_id
        )

    # Step 4: Persist conversational history in SQLite
    try:
        log_chat_message(
            message_id=user_msg_id,
            session_id=session_id,
            sender="user",
            content=query,
            citations=None,
            verified=True,
            engine="user"
        )
        log_chat_message(
            message_id=asst_msg_id,
            session_id=session_id,
            sender="assistant",
            content=answer_text,
            citations=[c.model_dump() for c in citations],
            verified=is_verified,
            engine=engine_used
        )
    except Exception as e:
        logger.warning(f"Failed to log chat turn to SQLite: {e}")

    return ChatResponse(
        response=answer_text,
        citations=citations,
        session_id=session_id,
        verified=is_verified,
        confidence=confidence,
        engine=engine_used,
        retrieval_count=len(retrieved_chunks)
    )

@router.post(
    "/chat/stream",
    summary="Academic Chatbot Query (Streaming SSE)",
    description="Streams institutional answers in real time using Server-Sent Events (SSE). Emits token, sources, done, and error events."
)
async def chat_stream(request: ChatRequest):
    query = request.query.strip()
    if not query:
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty or only whitespace."
        )
    if len(query) > 1000:
        raise HTTPException(
            status_code=400,
            detail="Query exceeds maximum allowed length of 1000 characters."
        )

    session_id = request.session_id or f"sess-{uuid.uuid4().hex[:12]}"
    user_msg_id = f"msg-user-{uuid.uuid4().hex[:8]}"
    asst_msg_id = f"msg-asst-{uuid.uuid4().hex[:8]}"
    kb_fingerprint = kb_fingerprint_tracker.get_fingerprint()

    # Step 0: Check response cache
    cached = response_cache.get(
        query=query,
        kb_fingerprint=kb_fingerprint,
        document_id=request.document_id
    )
    if cached:
        async def cached_event_stream():
            try:
                log_chat_message(
                    message_id=user_msg_id,
                    session_id=session_id,
                    sender="user",
                    content=query,
                    citations=None,
                    verified=True,
                    engine="user"
                )
                log_chat_message(
                    message_id=asst_msg_id,
                    session_id=session_id,
                    sender="assistant",
                    content=cached["response"],
                    citations=[c.model_dump() for c in cached["citations"]],
                    verified=(cached["confidence"] != "none"),
                    engine=f"{cached['engine']} (cached)"
                )
            except Exception as e:
                logger.warning(f"Failed to log cached stream turn to SQLite: {e}")

            cached_engine = f"{cached['engine']} (cached)"
            done_payload = {
                "session_id": session_id,
                "verified": cached["confidence"] != "none",
                "engine": cached_engine,
                "confidence": cached["confidence"],
                "cached": True,
                "retrieval_count": cached["retrieval_count"]
            }
            yield f"event: token\ndata: {json.dumps({'text': cached['response']})}\n\n"
            yield f"event: sources\ndata: {json.dumps({'citations': [c.model_dump() for c in cached['citations']]})}\n\n"
            yield f"event: done\ndata: {json.dumps(done_payload)}\n\n"

        return StreamingResponse(
            cached_event_stream(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
                "X-Cache": "HIT"
            }
        )

    # Retrieval
    retrieved_chunks, has_sufficient_context = retriever_service.search(
        query=query,
        top_k=4,
        document_id=request.document_id
    )

    async def sse_event_stream():
        accumulated_text = ""
        captured_citations = []
        captured_engine = "unknown"
        captured_confidence = "high"
        has_error = False

        try:
            async for event_type, payload in llm_service.stream_answer(
                query=query,
                retrieved_chunks=retrieved_chunks,
                has_sufficient_context=has_sufficient_context
            ):
                if event_type == "token":
                    accumulated_text += payload.get("text", "")
                    yield f"event: token\ndata: {json.dumps(payload)}\n\n"
                elif event_type == "sources":
                    captured_citations = payload.get("citations", [])
                    yield f"event: sources\ndata: {json.dumps(payload)}\n\n"
                elif event_type == "done":
                    captured_engine = payload.get("engine", "unknown")
                    captured_confidence = payload.get("confidence", "high")
                    done_payload = {
                        "session_id": session_id,
                        "verified": captured_confidence != "none",
                        "engine": captured_engine,
                        "confidence": captured_confidence,
                        "retrieval_count": payload.get("retrieval_count", len(retrieved_chunks))
                    }
                    yield f"event: done\ndata: {json.dumps(done_payload)}\n\n"
                elif event_type == "error":
                    has_error = True
                    yield f"event: error\ndata: {json.dumps(payload)}\n\n"
        except Exception as exc:
            has_error = True
            logger.error(f"Error during SSE generation: {exc}")
            yield f"event: error\ndata: {json.dumps({'detail': str(exc)})}\n\n"

        # Log turn to SQLite if not failed midway
        if not has_error and accumulated_text:
            is_verified = (captured_confidence != "none")
            try:
                log_chat_message(
                    message_id=user_msg_id,
                    session_id=session_id,
                    sender="user",
                    content=query,
                    citations=None,
                    verified=True,
                    engine="user"
                )
                log_chat_message(
                    message_id=asst_msg_id,
                    session_id=session_id,
                    sender="assistant",
                    content=accumulated_text,
                    citations=captured_citations,
                    verified=is_verified,
                    engine=captured_engine
                )
            except Exception as e:
                logger.warning(f"Failed to log streamed chat turn to SQLite: {e}")

            # Store verified response in cache
            if is_verified:
                response_cache.set(
                    query=query,
                    kb_fingerprint=kb_fingerprint,
                    response_text=accumulated_text,
                    citations=[Citation(**c) for c in captured_citations],
                    confidence=captured_confidence,
                    engine=captured_engine,
                    retrieval_count=len(retrieved_chunks),
                    document_id=request.document_id
                )

    return StreamingResponse(
        sse_event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
            "X-Cache": "MISS"
        }
    )
