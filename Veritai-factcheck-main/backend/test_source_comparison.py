import pytest
from services.search import _credibility


class TestSourceComparison:
    """Test cases for comparing credibility across different source types."""

    def test_government_vs_entertainment(self):
        """Compare government sources with entertainment sources."""
        gov_url = "https://www.cdc.gov/coronavirus/2019-ncov/vaccines"
        entertainment_url = "https://www.imdb.com/title/tt1234567"
        
        gov_score = _credibility(gov_url)
        entertainment_score = _credibility(entertainment_url)
        
        assert gov_score > entertainment_score
        assert gov_score == 100
        assert entertainment_score == 5
        print(f"Government ({gov_score}) vs Entertainment ({entertainment_score}): Government wins")

    def test_wikipedia_vs_goodreads(self):
        """Compare Wikipedia (reference) with Goodreads (books/fiction)."""
        wiki_url = "https://en.wikipedia.org/wiki/Albert_Einstein"
        goodreads_url = "https://www.goodreads.com/book/show/123456"
        
        wiki_score = _credibility(wiki_url)
        goodreads_score = _credibility(goodreads_url)
        
        assert wiki_score > goodreads_score
        assert wiki_score >= 90
        assert goodreads_score <= 5
        print(f"Wikipedia ({wiki_score}) vs Goodreads ({goodreads_score}): Wikipedia wins")

    def test_bbc_vs_reddit(self):
        """Compare BBC News (trusted news) with Reddit (social media)."""
        bbc_url = "https://www.bbc.com/news/world"
        reddit_url = "https://www.reddit.com/r/news"
        
        bbc_score = _credibility(bbc_url)
        reddit_score = _credibility(reddit_url)
        
        assert bbc_score > reddit_score
        assert bbc_score >= 90
        assert reddit_score <= 50
        print(f"BBC ({bbc_score}) vs Reddit ({reddit_score}): BBC wins")

    def test_nih_vs_quora(self):
        """Compare NIH (research) with Quora (user-generated content)."""
        nih_url = "https://www.nih.gov/news-events/research-findings"
        quora_url = "https://www.quora.com/questions/medical-advice"
        
        nih_score = _credibility(nih_url)
        quora_score = _credibility(quora_url)
        
        assert nih_score > quora_score
        assert nih_score == 100
        assert quora_score <= 50
        print(f"NIH ({nih_score}) vs Quora ({quora_score}): NIH wins")

    def test_reuters_vs_netflix(self):
        """Compare Reuters (news) with Netflix (entertainment)."""
        reuters_url = "https://www.reuters.com/world/us"
        netflix_url = "https://www.netflix.com/watch/81234567"
        
        reuters_score = _credibility(reuters_url)
        netflix_score = _credibility(netflix_url)
        
        assert reuters_score > netflix_score
        assert reuters_score >= 90
        assert netflix_score <= 5
        print(f"Reuters ({reuters_score}) vs Netflix ({netflix_score}): Reuters wins")

    def test_nature_vs_wattpad(self):
        """Compare Nature (scientific journal) with Wattpad (fiction writing)."""
        nature_url = "https://www.nature.com/articles/s41586-020-2008-3"
        wattpad_url = "https://www.wattpad.com/stories/sci-fi"
        
        nature_score = _credibility(nature_url)
        wattpad_score = _credibility(wattpad_url)
        
        assert nature_score > wattpad_score
        assert nature_score >= 90
        assert wattpad_score <= 5
        print(f"Nature ({nature_score}) vs Wattpad ({wattpad_score}): Nature wins")

    def test_factcheck_vs_dramatv(self):
        """Compare Snopes (fact-check) with drama wiki (TV shows)."""
        snopes_url = "https://www.snopes.com/fact-check/article"
        drama_url = "https://www.mydramalist.com/shows"
        
        snopes_score = _credibility(snopes_url)
        drama_score = _credibility(drama_url)
        
        assert snopes_score > drama_score
        assert snopes_score >= 80
        assert drama_score <= 5
        print(f"Snopes ({snopes_score}) vs Drama Wiki ({drama_score}): Snopes wins")

    def test_edu_vs_pinterest(self):
        """Compare educational institution with Pinterest (social media)."""
        edu_url = "https://www.stanford.edu/research/findings"
        pinterest_url = "https://www.pinterest.com/pins/12345"
        
        edu_score = _credibility(edu_url)
        pinterest_score = _credibility(pinterest_url)
        
        assert edu_score > pinterest_score
        assert edu_score >= 80
        assert pinterest_score <= 5
        print(f"Stanford (.edu) ({edu_score}) vs Pinterest ({pinterest_score}): Stanford wins")

    def test_who_vs_imdb_vs_reddit(self):
        """Compare three sources: WHO (trusted) vs IMDB (entertainment) vs Reddit (social)."""
        who_url = "https://www.who.int/health/guidelines"
        imdb_url = "https://www.imdb.com/title/tt1234567"
        reddit_url = "https://www.reddit.com/r/health"
        
        who_score = _credibility(who_url)
        imdb_score = _credibility(imdb_url)
        reddit_score = _credibility(reddit_url)
        
        # WHO should be highest, IMDB lowest
        assert who_score > reddit_score > imdb_score
        assert who_score == 100
        assert imdb_score == 5
        print(f"WHO ({who_score}) > Reddit ({reddit_score}) > IMDB ({imdb_score})")

    def test_multiple_trusted_sources_ranking(self):
        """Compare multiple trusted sources to verify relative ranking."""
        sources = {
            "WHO": ("https://www.who.int/news", 100),
            "BBC": ("https://www.bbc.com/news", 90),
            "Reuters": ("https://www.reuters.com/world", 90),
            "Wikipedia": ("https://en.wikipedia.org/wiki/Topic", 90),
            "Stanford": ("https://www.stanford.edu/page", 80),
            "Snopes": ("https://www.snopes.com/fact-check", 80),
        }
        
        scores = {name: _credibility(url) for name, (url, expected) in sources.items()}
        
        # Verify all are trusted (>= 80)
        for name, score in scores.items():
            assert score >= 80, f"{name} should score >= 80, got {score}"
        
        # WHO should be highest
        assert scores["WHO"] >= 100
        print("All trusted sources scored >= 80")
        print(f"Ranking: {sorted(scores.items(), key=lambda x: x[1], reverse=True)}")

    def test_entertainment_sources_all_lowest(self):
        """Verify all entertainment sources get lowest credibility (5)."""
        entertainment_sources = {
            "IMDB": "https://www.imdb.com/title",
            "Goodreads": "https://www.goodreads.com/book",
            "Wattpad": "https://www.wattpad.com/stories",
            "Netflix": "https://www.netflix.com/watch",
            "Fanfiction": "https://www.fanfiction.net/story",
            "TVTropes": "https://tvtropes.org/pmwiki",
            "Hotstar": "https://www.hotstar.com/movies",
            "RoyalRoad": "https://www.royalroad.com/fiction",
        }
        
        scores = {name: _credibility(url) for name, url in entertainment_sources.items()}
        
        # All should score 5 (lowest)
        for name, score in scores.items():
            assert score == 5, f"{name} should score 5, got {score}"
        
        print("All entertainment sources correctly scored 5 (blocked)")

    def test_credibility_gap_analysis(self):
        """Analyze credibility gaps between different source categories."""
        categories = {
            "government": "https://www.cdc.gov/page",
            "research": "https://www.nature.com/article",
            "news": "https://www.bbc.com/news",
            "education": "https://www.mit.edu/page",
            "factcheck": "https://www.snopes.com/fact-check",
            "social_media": "https://www.reddit.com/r/news",
            "entertainment": "https://www.imdb.com/title",
        }
        
        scores = {cat: _credibility(url) for cat, url in categories.items()}
        
        print("\nCredibility Scores by Category:")
        for cat in sorted(scores.keys(), key=lambda x: scores[x], reverse=True):
            print(f"  {cat}: {scores[cat]}")
        
        # Verify gaps
        assert scores["government"] > scores["factcheck"] >= scores["social_media"] > scores["entertainment"]
        print("\nCredibility hierarchy confirmed: Government > Factcheck >= Social > Entertainment")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
