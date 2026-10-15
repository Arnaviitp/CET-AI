import asyncio
import logging
import os
import requests
from typing import List, Dict, Any, Tuple
from ..config import settings
from ..models.schemas import Citation

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are the CET AI Academic Assistant for IIT Patna Centre for Educational Technology (CET).

CRITICAL OPERATIONAL GUARDRAILS:
1. STRICT SOURCE GROUNDING: Answer using ONLY the verified source passages provided below.
2. NO INVENTING OR HALLUCINATION: Avoid inventing or guessing admissions cutoffs, deadlines, fees, or policies.
3. ADMIT UNKNOWN: If the provided sources do not contain the answer, you MUST state clearly that the verified public sources do not contain this information.
4. VERIFIED VS UNCERTAINTY: Clearly distinguish verified facts from uncertainty or general recommendations.
5. CLICKABLE CITATIONS: Provide clickable markdown source links in your answer: [Document Title](source_url).
6. INDEPENDENT PROTOTYPE: Always uphold that this chatbot is an independent student academic companion prototype and is NOT officially endorsed by IIT Patna.
7. CREDENTIAL SAFETY: Never ask for, accept, or process student passwords, login credentials, or private Moodle submissions.
8. FORMATTING: Structure your answer cleanly with Markdown headings (###), bold key terms, and bullet points for readability.
"""

class LLMService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.model_name = settings.GEMINI_MODEL
        self._gemini_client = None
        self._init_gemini()

    def _init_gemini(self):
        """Initializes Google Gemini if API key is configured in environment."""
        if self.api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self._gemini_client = genai.GenerativeModel(self.model_name)
                logger.info(f"Google Gemini generative AI client initialized with model '{self.model_name}'.")
            except Exception as e:
                logger.warning(f"Failed to initialize Gemini client: {e}")
                self._gemini_client = None
        else:
            logger.info("No GEMINI_API_KEY provided. Operating in dual-provider / grounded mode.")

    def _format_context(self, retrieved_chunks: List[Dict[str, Any]]) -> str:
        """Formats retrieved chunks into numbered context blocks for prompt injection."""
        context_parts = []
        for i, chunk in enumerate(retrieved_chunks, 1):
            source_url = chunk.get("source_url", "")
            title = chunk.get("page_title", "")
            page = chunk.get("page_number", 1)
            text = chunk.get("text", "")
            section = chunk.get("section", "")
            context_parts.append(
                f"[SOURCE {i}] (Title: {title}, Section: {section}, Page: {page}, URL: {source_url})\n{text}"
            )
        return "\n\n".join(context_parts)

    def _call_gemini(self, prompt: str) -> str:
        """Synchronous Gemini generation call executed in thread pool."""
        if not self._gemini_client:
            raise ValueError("Gemini client not initialized")
        response = self._gemini_client.generate_content(prompt)
        if response and response.text:
            return response.text
        raise RuntimeError("Empty response received from Gemini API")

    def _call_openrouter(self, prompt: str) -> str:
        """Synchronous OpenRouter generation call executed in thread pool."""
        if not settings.OPENROUTER_API_KEY:
            raise ValueError("OpenRouter API key not configured")
        
        headers = {
            "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://cet.iitp.ac.in",
            "X-Title": "CET AI Academic Assistant"
        }
        payload = {
            "model": settings.OPENROUTER_MODEL,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.2,
            "max_tokens": 1200
        }
        res = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=settings.LLM_TIMEOUT_SECONDS
        )
        if res.status_code == 200:
            data = res.json()
            return data["choices"][0]["message"]["content"]
        else:
            raise RuntimeError(f"OpenRouter returned HTTP {res.status_code}: {res.text[:200]}")

    def _build_grounded_fallback_response(
        self,
        query: str,
        retrieved_chunks: List[Dict[str, Any]],
        has_sufficient_context: bool,
        api_notice: str = ""
    ) -> str:
        """
        Deterministic, hallucination-free response generation.
        Used when LLM APIs are unavailable or when context is insufficient.
        """
        disclaimer_footer = (
            f"\n\n---\n*Disclaimer: CET AI is an independent academic companion prototype and is not officially endorsed by IIT Patna. "
            f"For official circulars and notices, please consult [{settings.INSTITUTE_NAME}]({settings.OFFICIAL_PORTAL}).*"
        )

        if not has_sufficient_context or not retrieved_chunks:
            return (
                f"Based on the verified public records currently available from the **IIT Patna Centre for Educational Technology (CET)**, "
                f"there is **no supporting information** to answer your question regarding:\n\n"
                f"> \"{query}\"\n\n"
                f"### What you can do:\n"
                f"• Check the official CET website: [{settings.OFFICIAL_PORTAL}]({settings.OFFICIAL_PORTAL})\n"
                f"• For formal administrative or academic questions, contact the CET Office at `cet_office@iitp.ac.in`\n"
                f"• For Moodle LMS access, visit [{settings.INSTITUTE_NAME} Moodle](https://moodle.iitp.ac.in/) directly"
                f"{disclaimer_footer}"
            )

        lines = []
        if api_notice:
            lines.append(f"> ℹ️ *{api_notice}*\n")

        lines.append("Based on verified public records from the **IIT Patna Centre for Educational Technology (CET)**:\n")

        # Group unique chunks by document section
        seen_sections = set()
        for chunk in retrieved_chunks:
            section = chunk.get("section", "").strip()
            text = chunk.get("text", "").strip()
            title = chunk.get("page_title", "CET Document")
            
            sec_key = f"{title}-{section}"
            if sec_key in seen_sections:
                continue
            seen_sections.add(sec_key)

            if section:
                lines.append(f"### {section}")
            lines.append(f"{text}\n")

        # Add clean source links section
        lines.append("### Verified Source References:")
        seen_urls = set()
        for chunk in retrieved_chunks:
            url = chunk.get("source_url", settings.OFFICIAL_PORTAL)
            title = chunk.get("page_title", "CET Portal")
            section = chunk.get("section", "")
            key = f"{title}-{url}"
            if key not in seen_urls:
                seen_urls.add(key)
                sec_suffix = f" (*{section}*)" if section else ""
                lines.append(f"• [{title}]({url}){sec_suffix}")

        lines.append(disclaimer_footer)
        return "\n".join(lines)

    async def generate_answer(
        self,
        query: str,
        retrieved_chunks: List[Dict[str, Any]],
        has_sufficient_context: bool
    ) -> Tuple[str, List[Citation], str, str]:
        """
        Generates an answer using primary Google Gemini LLM, secondary OpenRouter LLM,
        or deterministic verified grounded fallback.
        Returns:
            Tuple of (response_text, citations_list, confidence, engine_name)
        """
        # Convert retrieved chunks to Citation models
        citations = []
        for c in retrieved_chunks:
            citations.append(Citation(
                doc_title=c["page_title"],
                source_url=c["source_url"],
                page=c.get("page_number", 1),
                retrieval_date=c["retrieval_date"],
                label=c.get("label", c["page_title"]),
                snippet=c.get("snippet")
            ))

        # Case 1: No supporting information found in verified knowledge base
        if not has_sufficient_context or not retrieved_chunks:
            response_text = self._build_grounded_fallback_response(
                query=query,
                retrieved_chunks=[],
                has_sufficient_context=False
            )
            return response_text, [], "none", "retriever-filter"

        # Prepare verified context prompt
        context_str = self._format_context(retrieved_chunks)
        full_prompt = (
            f"{SYSTEM_PROMPT}\n\n"
            f"--- VERIFIED CONTEXT PASSAGES FROM IIT PATNA CET ---\n{context_str}\n\n"
            f"--- STUDENT QUESTION ---\n{query}\n\n"
            f"Please provide an accurate, helpful answer grounded strictly in the context above. "
            f"Structure clearly with Markdown headings (###), bold highlights, and bullet points. "
            f"Include clickable markdown links [Page Title](source_url) for any cited facts. "
            f"If the context does not answer a specific part, explicitly state that."
        )

        loop = asyncio.get_running_loop()

        # Case 2: Try Primary Provider (Google Gemini)
        if self._gemini_client:
            try:
                ans_text = await asyncio.wait_for(
                    loop.run_in_executor(None, self._call_gemini, full_prompt),
                    timeout=settings.LLM_TIMEOUT_SECONDS
                )
                if ans_text and ans_text.strip():
                    ans_text = ans_text.strip()
                    
                    # Ensure source reference links are included
                    if "http" not in ans_text:
                        source_links = ["\n\n### Verified Source References:"]
                        seen_urls = set()
                        for c in citations:
                            if c.source_url not in seen_urls:
                                seen_urls.add(c.source_url)
                                source_links.append(f"• [{c.doc_title}]({c.source_url})")
                        ans_text += "\n" + "\n".join(source_links)

                    if "officially endorsed" not in ans_text.lower():
                        ans_text += (
                            f"\n\n---\n*Disclaimer: CET AI is an independent academic prototype and is not officially endorsed by IIT Patna. "
                            f"Official portal: [{settings.OFFICIAL_PORTAL}]({settings.OFFICIAL_PORTAL}).*"
                        )
                    engine_name = self.model_name if self.model_name.startswith("gemini") else f"gemini-{self.model_name}"
                    return ans_text, citations, "high", engine_name
            except Exception as e:
                logger.warning(f"Primary provider (Gemini) encountered error/timeout: {e}. Attempting secondary provider.")

        # Case 3: Try Secondary Provider (OpenRouter)
        if settings.OPENROUTER_API_KEY:
            try:
                ans_text = await asyncio.wait_for(
                    loop.run_in_executor(None, self._call_openrouter, full_prompt),
                    timeout=settings.LLM_TIMEOUT_SECONDS
                )
                if ans_text and ans_text.strip():
                    ans_text = ans_text.strip()
                    
                    # Ensure source reference links are included
                    if "http" not in ans_text:
                        source_links = ["\n\n### Verified Source References:"]
                        seen_urls = set()
                        for c in citations:
                            if c.source_url not in seen_urls:
                                seen_urls.add(c.source_url)
                                source_links.append(f"• [{c.doc_title}]({c.source_url})")
                        ans_text += "\n" + "\n".join(source_links)

                    if "officially endorsed" not in ans_text.lower():
                        ans_text += (
                            f"\n\n---\n*Disclaimer: CET AI is an independent academic prototype and is not officially endorsed by IIT Patna. "
                            f"Official portal: [{settings.OFFICIAL_PORTAL}]({settings.OFFICIAL_PORTAL}).*"
                        )
                    return ans_text, citations, "high", f"openrouter-{settings.OPENROUTER_MODEL}"
            except Exception as e:
                logger.warning(f"Secondary provider (OpenRouter) encountered error/timeout: {e}. Falling back to verified grounded engine.")

        # Case 4: Final Deterministic Verified Grounded Engine Fallback
        had_remote_apis = bool(self._gemini_client or settings.OPENROUTER_API_KEY)
        engine_name = "verified-grounded-fallback" if had_remote_apis else "verified-grounded-engine"
        notice = "LLM synthesis service temporarily offline. Presenting verified excerpts directly from public records." if had_remote_apis else ""
        response_text = self._build_grounded_fallback_response(
            query=query,
            retrieved_chunks=retrieved_chunks,
            has_sufficient_context=True,
            api_notice=notice
        )
        confidence = "medium" if had_remote_apis else "high"
        return response_text, citations, confidence, engine_name

llm_service = LLMService()
