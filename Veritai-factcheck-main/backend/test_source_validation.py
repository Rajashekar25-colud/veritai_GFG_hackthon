import pytest
import asyncio
from services.llm import verify_claim


class TestSourceValidation:
    """Test cases for source credibility and filtering."""

    @pytest.mark.asyncio
    async def test_verify_claim_with_trusted_source(self):
        """Test that claims verified by government sources get high confidence."""
        claim = "The World Health Organization recommends vaccination for COVID-19"
        evidence = [
            {
                "title": "WHO COVID-19 Vaccination Guidelines",
                "url": "https://www.who.int/publications/coronavirus-disease-(covid-19)-vaccines",
                "snippet": "The WHO strongly recommends vaccination as the primary prevention strategy against COVID-19.",
                "credibility": 100
            }
        ]
        
        result = await verify_claim(claim, evidence)
        
        assert result["verdict"].lower() in ["true", "partially true"]
        assert result["confidence"] >= 70  # High confidence for WHO source
        assert result.get("reasoning", "").lower().find("who") >= 0 or result["confidence"] >= 70

    @pytest.mark.asyncio
    async def test_verify_claim_blocks_entertainment_source(self):
        """Test that entertainment sources are filtered and verdict returns Unverifiable."""
        claim = "Spider-Man can shoot webs from his wrists"
        evidence = [
            {
                "title": "Spider-Man Powers - IMDb",
                "url": "https://www.imdb.com/title/tt0145487/",
                "snippet": "Spider-Man has the ability to shoot webs from his wrists in this film series.",
                "credibility": 5
            }
        ]
        
        result = await verify_claim(claim, evidence)
        
        assert result["verdict"].lower() == "unverifiable"
        assert result["confidence"] <= 40  # Low confidence
        assert "insufficient" in result.get("correct_answer", "").lower() or "reliable" in result.get("reasoning", "").lower()

    @pytest.mark.asyncio
    async def test_verify_claim_with_news_source(self):
        """Test that reputable news sources provide medium-to-high confidence."""
        claim = "Apple released the iPhone 15 in 2023"
        evidence = [
            {
                "title": "Apple Announces iPhone 15",
                "url": "https://www.bbc.com/news/technology",
                "snippet": "Apple has officially announced the iPhone 15 with advanced features.",
                "credibility": 90
            }
        ]
        
        result = await verify_claim(claim, evidence)
        
        assert result["verdict"].lower() in ["true", "partially true"]
        assert result["confidence"] >= 70
        assert result["reasoning"] != ""

    @pytest.mark.asyncio
    async def test_verify_claim_with_wikipedia(self):
        """Test that Wikipedia sources receive appropriate confidence levels."""
        claim = "Paris is the capital of France"
        evidence = [
            {
                "title": "Paris",
                "url": "https://en.wikipedia.org/wiki/Paris",
                "snippet": "Paris is the capital and most populous city of France.",
                "credibility": 90
            }
        ]
        
        result = await verify_claim(claim, evidence)
        
        assert result["verdict"].lower() == "true"
        assert result["confidence"] >= 85
        assert result["correct_answer"] != ""

    @pytest.mark.asyncio
    async def test_no_evidence_returns_unverifiable(self):
        """Test that claims with no evidence return Unverifiable."""
        claim = "Some random unverifiable claim"
        evidence = []
        
        result = await verify_claim(claim, evidence)
        
        assert result["verdict"].lower() == "unverifiable"
        assert result["confidence"] <= 30
        assert result["correct_answer"] == "" or result["correct_answer"] != claim

    @pytest.mark.asyncio
    async def test_mixed_sources_prioritizes_trusted(self):
        """Test that trusted sources are prioritized over unverified sources."""
        claim = "COVID-19 vaccines have been scientifically tested"
        evidence = [
            {
                "title": "Random Blog Post",
                "url": "https://randomblog.com/vaccine-opinion",
                "snippet": "My personal opinion on vaccines...",
                "credibility": 30
            },
            {
                "title": "NIH Vaccine Safety Data",
                "url": "https://www.nih.gov/news-events/news-releases/vaccine-safety",
                "snippet": "The NIH confirms extensive testing and safety protocols for COVID-19 vaccines.",
                "credibility": 100
            }
        ]
        
        result = await verify_claim(claim, evidence)
        
        assert result["verdict"].lower() in ["true", "partially true"]
        assert result["confidence"] >= 75
        assert "nih" in result.get("reasoning", "").lower() or result["confidence"] >= 75


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
