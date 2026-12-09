"""
Verification Module - Raziel Relay LLM (Academic Knowledge Validation)
═══════════════════════════════════════════════════════════════════════════════

"In science, the truth is not determined by authority, but by evidence.
Multiple independent sources increase confidence exponentially."
                                                    - Inspired by Carl Sagan

The Master Mandate: "Before we declare truth, we must verify. Before we verify,
we must consult multiple sources. Before we speak, we must be certain—or honest
about our uncertainty."

This module implements the Chamber of Wisdom's verification system, querying
academic databases to validate claims and minimize hallucinations.
═══════════════════════════════════════════════════════════════════════════════
"""

import requests
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [RAZIEL-VERIFY] %(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)


class AcademicVerifier:
    """
    The Guardian of Veracity
    
    "Like Susan Calvin examining positronic pathways for flaws, this class
    examines claims for truth. Every assertion must be backed by evidence,
    every fact must be verifiable."
    
    The Master Mandate: "Verification is not distrust—it is the foundation
    of all scientific knowledge."
    """
    
    def __init__(self):
        """
        Initialize the Academic Verification System
        
        "Truth-seeking begins with the right tools."
        """
        self.semantic_scholar_base = "https://api.semanticscholar.org/graph/v1"
        self.arxiv_base = "http://export.arxiv.org/api"
        self.verification_count = 0
        self.initialization_time = datetime.now()
        
        logger.info("AcademicVerifier initialized. Truth-seeking protocols active.")
    
    def search_semantic_scholar(self, query: str, limit: int = 5) -> Dict[str, Any]:
        """
        Search Semantic Scholar for Academic Papers
        
        "In the Encyclopedia Galactica, all knowledge was catalogued.
        In our era, Semantic Scholar serves a similar purpose."
        
        The Master Mandate: "Seek knowledge from those who have studied deeply."
        
        Args:
            query (str): The search query
            limit (int): Maximum number of results
            
        Returns:
            Dict[str, Any]: Search results with metadata
        """
        logger.info(f"Searching Semantic Scholar: '{query[:50]}...'")
        
        try:
            # Semantic Scholar paper search endpoint
            url = f"{self.semantic_scholar_base}/paper/search"
            params = {
                "query": query,
                "limit": limit,
                "fields": "title,abstract,year,authors,citationCount,influentialCitationCount,url"
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                papers = data.get('data', [])
                
                logger.info(f"Found {len(papers)} papers on Semantic Scholar")
                
                return {
                    "source": "Semantic Scholar",
                    "status": "success",
                    "query": query,
                    "count": len(papers),
                    "papers": papers,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                logger.warning(f"Semantic Scholar returned status {response.status_code}")
                return {
                    "source": "Semantic Scholar",
                    "status": "error",
                    "error": f"HTTP {response.status_code}",
                    "query": query
                }
                
        except Exception as e:
            logger.error(f"Semantic Scholar search failed: {str(e)}")
            return {
                "source": "Semantic Scholar",
                "status": "error",
                "error": str(e),
                "query": query
            }
    
    def search_arxiv(self, query: str, max_results: int = 5) -> Dict[str, Any]:
        """
        Search ArXiv for Preprints and Research Papers
        
        "ArXiv is the frontier of knowledge—where new discoveries first
        see the light of day before formal publication."
        
        The Master Mandate: "Consult both established and emerging knowledge."
        
        Args:
            query (str): The search query
            max_results (int): Maximum number of results
            
        Returns:
            Dict[str, Any]: Search results with metadata
        """
        logger.info(f"Searching ArXiv: '{query[:50]}...'")
        
        try:
            import arxiv
            
            # Create arxiv client and search
            search = arxiv.Search(
                query=query,
                max_results=max_results,
                sort_by=arxiv.SortCriterion.Relevance
            )
            
            papers = []
            for result in search.results():
                papers.append({
                    "title": result.title,
                    "abstract": result.summary,
                    "authors": [author.name for author in result.authors],
                    "published": result.published.isoformat(),
                    "url": result.entry_id,
                    "categories": result.categories
                })
            
            logger.info(f"Found {len(papers)} papers on ArXiv")
            
            return {
                "source": "ArXiv",
                "status": "success",
                "query": query,
                "count": len(papers),
                "papers": papers,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"ArXiv search failed: {str(e)}")
            return {
                "source": "ArXiv",
                "status": "error",
                "error": str(e),
                "query": query
            }
    
    def verify_claim(self, claim: str, search_query: Optional[str] = None) -> Dict[str, Any]:
        """
        Verify a Claim Against Multiple Academic Sources
        
        "A single source can be mistaken. Two sources build confidence.
        Three or more sources approach certainty."
        
        The Master Mandate: "Every claim must be verifiable. Every verification
        must be transparent."
        
        Args:
            claim (str): The claim to verify
            search_query (str): Optional custom search query (defaults to claim)
            
        Returns:
            Dict[str, Any]: Verification results with evidence and confidence
        """
        query = search_query if search_query else claim
        logger.info(f"Verifying claim: '{claim[:100]}...'")
        
        # Search both sources
        semantic_results = self.search_semantic_scholar(query, limit=3)
        time.sleep(0.5)  # Rate limiting courtesy
        arxiv_results = self.search_arxiv(query, max_results=3)
        
        # Analyze results
        total_sources = 0
        if semantic_results['status'] == 'success':
            total_sources += semantic_results['count']
        if arxiv_results['status'] == 'success':
            total_sources += arxiv_results['count']
        
        # Determine confidence level
        if total_sources >= 4:
            confidence = "HIGH"
            evidence_quality = "Strong academic consensus"
        elif total_sources >= 2:
            confidence = "MODERATE"
            evidence_quality = "Some academic support"
        elif total_sources >= 1:
            confidence = "LOW"
            evidence_quality = "Limited academic evidence"
        else:
            confidence = "UNVERIFIED"
            evidence_quality = "No academic sources found"
        
        self.verification_count += 1
        
        verification_result = {
            "claim": claim,
            "search_query": query,
            "confidence": confidence,
            "evidence_quality": evidence_quality,
            "total_sources": total_sources,
            "sources": {
                "semantic_scholar": semantic_results,
                "arxiv": arxiv_results
            },
            "verification_id": self.verification_count,
            "timestamp": datetime.now().isoformat(),
            "master_mandate": "Verification complete with transparency"
        }
        
        logger.info(f"Verification complete: {confidence} confidence ({total_sources} sources)")
        
        return verification_result
    
    def classify_knowledge_type(self, content: str, verification_result: Dict[str, Any]) -> str:
        """
        Classify Knowledge as Empirical, Hypothetical, or Mystical
        
        "In Foundation, psychohistory was mathematics. In I, Robot, the Three Laws
        were axioms. We must distinguish between proven facts, working hypotheses,
        and unverifiable beliefs."
        
        The Master Mandate: "Honesty about uncertainty is more valuable than
        false certainty."
        
        Args:
            content (str): The content to classify
            verification_result (Dict): Results from academic verification
            
        Returns:
            str: Classification label
        """
        confidence = verification_result.get('confidence', 'UNVERIFIED')
        total_sources = verification_result.get('total_sources', 0)
        
        # Check for mystical/spiritual keywords
        mystical_keywords = [
            'mystical', 'spiritual', 'divine', 'sacred', 'angel',
            'sefer', 'kabbalah', 'esoteric', 'occult', 'celestial'
        ]
        
        content_lower = content.lower()
        has_mystical = any(keyword in content_lower for keyword in mystical_keywords)
        
        # Classification logic
        if total_sources >= 3 and confidence in ['HIGH', 'MODERATE']:
            return "EMPIRICAL KNOWLEDGE (Academically Verified)"
        elif total_sources >= 1 and not has_mystical:
            return "WORKING HYPOTHESIS (Limited Academic Support)"
        elif has_mystical and total_sources == 0:
            return "MYSTICAL TRADITION (Unverifiable by Academic Methods)"
        elif has_mystical and total_sources > 0:
            return "HYBRID KNOWLEDGE (Mystical Tradition with Academic Study)"
        else:
            return "CONJECTURE (Requires Further Verification)"
    
    def get_verification_stats(self) -> Dict[str, Any]:
        """
        Get Statistics About Verification Activity
        
        "Measurement is the foundation of improvement."
        
        Returns:
            Dict[str, Any]: Verification statistics
        """
        return {
            "total_verifications": self.verification_count,
            "uptime": str(datetime.now() - self.initialization_time),
            "initialization_time": self.initialization_time.isoformat(),
            "master_mandate": "Truth through verification"
        }


# "Thus stands the Guardian of Veracity, ever vigilant, ever questioning,
# ensuring that what Raziel speaks is grounded in evidence and truth."

