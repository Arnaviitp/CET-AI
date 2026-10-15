from pydantic import BaseModel, Field
from typing import List, Optional

class Citation(BaseModel):
    doc_title: str = Field(..., description="Official title of the cited document or web page")
    source_url: str = Field(..., description="Verifiable public URL on cet.iitp.ac.in or official subdomains")
    page: Optional[int] = Field(None, description="Page or section number if applicable")
    retrieval_date: str = Field(..., description="ISO 8601 timestamp of when document was indexed")
    label: str = Field(..., description="User-friendly display label (e.g. 'Eligibility, Page 1')")
    snippet: Optional[str] = Field(None, description="Direct relevant quote from verified source")

class ChatRequest(BaseModel):
    query: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="The student or applicant academic query to resolve against CET public records",
        examples=["What are the admission eligibility requirements for BS in CSDA?"]
    )
    session_id: Optional[str] = Field(
        None,
        description="Optional session ID for grouping conversational turns"
    )
    document_id: Optional[str] = Field(
        None,
        description="Optional specific document ID to restrict query scope"
    )

class ChatResponse(BaseModel):
    response: str = Field(..., description="Source-grounded answer or clear statement of missing info")
    citations: List[Citation] = Field(default_factory=list, description="Verifiable clickable citations")
    session_id: str = Field(..., description="Active session ID")
    verified: bool = Field(True, description="True if answer is directly corroborated by indexed CET documents")
    confidence: str = Field("high", description="Confidence tier: 'high', 'medium', or 'none'")
    engine: str = Field("verified-grounded", description="Engine used (e.g., 'gemini-1.5-flash' or 'grounded-fallback')")
    retrieval_count: int = Field(0, description="Number of supporting document passages retrieved")
    disclaimer: str = Field(
        "CET AI is an independent academic companion prototype and is not officially endorsed by IIT Patna.",
        description="Institutional prototype disclaimer"
    )

class KnowledgeDocumentSummary(BaseModel):
    id: str
    page_title: str
    source_url: str
    retrieval_date: str
    category: str
    summary: str
    chunk_count: int

class KnowledgeListResponse(BaseModel):
    total_documents: int
    documents: List[KnowledgeDocumentSummary]
    reference_portal: str
    last_synced: str
    disclaimer: str

class HealthResponse(BaseModel):
    status: str
    version: str
    service: str
    environment: str
    llm_provider: str
    llm_status: str
    indexed_documents: int
    disclaimer: str

class ErrorResponse(BaseModel):
    detail: str
    code: str
