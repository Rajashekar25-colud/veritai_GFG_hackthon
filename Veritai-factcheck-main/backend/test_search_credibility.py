import pytest
from services.search import _credibility, _google_fallback


class TestSearchFiltering:
    """Test cases for search result filtering and credibility scoring."""

    def test_credibility_trusted_government(self):
        """Test government domain gets highest credibility score."""
        url = "https://www.who.int/news/coronavirus-disease"
        score = _credibility(url)
        assert score == 100, f"WHO should score 100, got {score}"

    def test_credibility_trusted_news(self):
        """Test major news outlets get high credibility."""
        urls = [
            "https://www.bbc.com/news",
            "https://www.reuters.com/world",
            "https://www.wikipedia.org/wiki/Example"
        ]
        for url in urls:
            score = _credibility(url)
            assert score >= 90, f"{url} should score >= 90, got {score}"

    def test_credibility_entertainment_blocked(self):
        """Test entertainment sources get very low credibility."""
        urls = [
            "https://www.imdb.com/title/tt1234",
            "https://www.goodreads.com/book/show/123",
            "https://www.netflix.com/watch/123",
            "https://tvtropes.org/pmwiki/pmwiki.php/Main/Example"
        ]
        for url in urls:
            score = _credibility(url)
            assert score <= 30, f"{url} should score <= 30, got {score}"

    def test_credibility_research(self):
        """Test scientific research sources get high credibility."""
        urls = [
            "https://www.nature.com/articles/example",
            "https://pubmed.ncbi.nlm.nih.gov/12345678",
            "https://www.ncbi.nlm.nih.gov/gene",
            "https://scholar.google.com/scholar"
        ]
        for url in urls:
            score = _credibility(url)
            assert score >= 85, f"{url} should score >= 85, got {score}"

    def test_credibility_education(self):
        """Test educational institutions get high credibility."""
        urls = [
            "https://www.mit.edu/research",
            "https://www.stanford.edu/news",
            "https://www.coursera.org/courses"
        ]
        for url in urls:
            score = _credibility(url)
            assert score >= 80, f"{url} should score >= 80, got {score}"

    def test_credibility_factcheck(self):
        """Test fact-checking sites get high credibility."""
        urls = [
            "https://www.snopes.com/fact-check",
            "https://www.factcheck.org/article",
            "https://www.politifact.com/statements"
        ]
        for url in urls:
            score = _credibility(url)
            assert score >= 80, f"{url} should score >= 80, got {score}"

    def test_credibility_social_media_low(self):
        """Test social media gets low credibility."""
        urls = [
            "https://www.reddit.com/r/news",
            "https://www.quora.com/questions",
            "https://www.twitter.com/user/status"
        ]
        for url in urls:
            score = _credibility(url)
            assert score <= 50, f"{url} should score <= 50, got {score}"

    def test_credibility_unknown_medium(self):
        """Test unknown sources get medium credibility."""
        url = "https://www.randomsite.com/article"
        score = _credibility(url)
        assert 40 <= score <= 60, f"Unknown source should score 40-60, got {score}"


class TestSearchResultsFiltering:
    """Test filtering of search results for source quality."""

    def test_trusted_sources_mixed_results(self):
        """Test that trusted sources rank higher than untrusted."""
        results = [
            {"title": "Entry 1", "url": "https://reddit.com/post", "snippet": "Reddit post", "credibility": _credibility("https://reddit.com/post")},
            {"title": "Entry 2", "url": "https://www.bbc.com/news", "snippet": "BBC news", "credibility": _credibility("https://www.bbc.com/news")},
            {"title": "Entry 3", "url": "https://imdb.com/title", "snippet": "IMDb", "credibility": _credibility("https://imdb.com/title")},
        ]
        
        # Sort by credibility (highest first)
        sorted_results = sorted(results, key=lambda x: x["credibility"], reverse=True)
        
        # BBC should be first
        assert sorted_results[0]["url"] == "https://www.bbc.com/news"
        # IMDB should be last
        assert sorted_results[2]["url"] == "https://imdb.com/title"

    def test_entertainment_sources_filtered(self):
        """Test that entertainment sources are properly marked with low credibility."""
        entertainment_urls = [
            "https://www.imdb.com",
            "https://www.wattpad.com",
            "https://www.goodreads.com",
            "https://www.netflix.com"
        ]
        
        for url in entertainment_urls:
            score = _credibility(url)
            assert score == 5, f"Entertainment source {url} should get score 5, got {score}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
