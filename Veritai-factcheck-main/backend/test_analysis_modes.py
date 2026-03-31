import pytest
import asyncio
from services.llm import (
    verify_claim,
    detect_ai_text,
    compare_texts,
    analyze_image_deepfake
)


class TestFactualAccuracy:
    """Test cases for Factual Accuracy analysis mode."""

    @pytest.mark.asyncio
    async def test_eiffel_tower_claim(self):
        """Test: Is it true that the Eiffel Tower grows in summer?"""
        claim = "The Eiffel Tower grows in summer"
        evidence = [
            {
                "title": "Eiffel Tower Thermal Expansion",
                "url": "https://www.britannica.com/structure/Eiffel_Tower",
                "snippet": "The Eiffel Tower is made of iron and experiences thermal expansion in summer, growing approximately 15 cm in height due to heat.",
                "credibility": 90
            }
        ]
        
        result = await verify_claim(claim, evidence)
        
        assert result["verdict"].lower() in ["true", "partially true"]
        assert result["confidence"] >= 70
        print(f"✓ Eiffel Tower claim verified: {result['verdict']}")

    @pytest.mark.asyncio
    async def test_false_medical_claim(self):
        """Test: Vaccines cause autism (FALSE claim)."""
        claim = "Vaccines cause autism"
        evidence = [
            {
                "title": "CDC: Vaccines Do Not Cause Autism",
                "url": "https://www.cdc.gov/vaccinesafety/concerns/autism.html",
                "snippet": "Extensive research has found no link between vaccines and autism. The original study claiming this link has been retracted.",
                "credibility": 100
            },
            {
                "title": "WHO: Vaccine Safety Facts",
                "url": "https://www.who.int/news-room/fact-sheets/detail/immunization-vaccines-and-biologicals",
                "snippet": "Multiple scientific studies have conclusively ruled out any connection between vaccines and autism spectrum disorder.",
                "credibility": 100
            }
        ]
        
        result = await verify_claim(claim, evidence)
        
        assert result["verdict"].lower() == "false"
        assert result["confidence"] >= 85
        print(f"✓ False medical claim correctly identified: {result['verdict']}")

    @pytest.mark.asyncio
    async def test_partially_true_claim(self):
        """Test: Climate change is caused entirely by humans (PARTIALLY TRUE)."""
        claim = "Climate change is caused entirely by humans"
        evidence = [
            {
                "title": "IPCC: Human Activity and Climate Change",
                "url": "https://www.ipcc.ch/assessment-report/ar6/",
                "snippet": "It is unequivocal that human influence has warmed the climate system. However, natural factors like solar cycles also play a role.",
                "credibility": 100
            }
        ]
        
        result = await verify_claim(claim, evidence)
        
        assert result["verdict"].lower() in ["partially true", "unverifiable"]
        assert 40 <= result["confidence"] <= 75
        print(f"✓ Partially true claim correctly identified: {result['verdict']}")


class TestAIDetection:
    """Test cases for AI Detection analysis mode."""

    @pytest.mark.asyncio
    async def test_detect_chatgpt_written_text(self):
        """Test: Detect if news snippet was written by ChatGPT."""
        ai_text = """
        It is important to note that artificial intelligence represents a significant technological advancement.
        Furthermore, one must consider the implications of machine learning algorithms in modern society.
        In conclusion, the integration of AI systems requires careful consideration of various factors.
        """
        
        result = await detect_ai_text(ai_text)
        
        assert result["ai_probability"] >= 50
        assert result["verdict"] in ["likely_ai", "possibly_ai"]
        print(f"✓ AI text detected with {result['ai_probability']}% probability")

    @pytest.mark.asyncio
    async def test_detect_human_written_text(self):
        """Test: Detect human-written article."""
        human_text = """
        I woke up yesterday and thought about the meeting. Honestly? I was worried.
        The project had been a mess—late submissions, contradictory feedback, you know how it goes.
        But then Sarah said something brilliant that just clicked, and suddenly everything made sense.
        We couldn't believe we hadn't thought of that. Anyway, we're moving forward now.
        """
        
        result = await detect_ai_text(human_text)
        
        assert result["ai_probability"] <= 50
        assert result["verdict"] in ["likely_human", "possibly_ai"]
        print(f"✓ Human text detected with {result['ai_probability']}% probability")

    @pytest.mark.asyncio
    async def test_detect_mixed_content(self):
        """Test: Detect mixed human/AI content."""
        mixed_text = """
        Yesterday I visited the museum for the first time in years.
        The exhibits were impressive and comprehensive in their presentation.
        Furthermore, the historical context provided significant educational value.
        I loved seeing the original paintings, though honestly the descriptions on the walls felt kinda robotic.
        """
        
        result = await detect_ai_text(mixed_text)
        
        assert 30 <= result["ai_probability"] <= 70
        assert result["verdict"] in ["possibly_ai", "likely_human"]
        print(f"✓ Mixed content detected with {result['ai_probability']}% probability")

    @pytest.mark.asyncio
    async def test_detect_corporate_email(self):
        """Test: Corporate email (formal but human-written)."""
        email_text = """
        Hi team,
        
        Quick update on the project status. We hit some blockers last week but resolved most of them.
        Sales numbers are up 15% compared to last month—really happy about that.
        
        Few things we need to focus on:
        1. Customer feedback on feature X
        2. Performance optimization for module Y
        3. Hiring two new engineers before Q3
        
        Let's discuss at standup tomorrow. Questions? Ping me.
        
        Thanks!
        """
        
        result = await detect_ai_text(email_text)
        
        assert result["ai_probability"] <= 60
        print(f"✓ Corporate email analyzed: {result['verdict']} ({result['ai_probability']}% AI)")


class TestDeepfakeForensics:
    """Test cases for Deepfake Forensics analysis mode."""

    @pytest.mark.asyncio
    async def test_analyze_authentic_photo(self):
        """Test: Verify if a profile picture is AI-generated (authentic)."""
        # Note: This would use actual image bytes in production
        # For testing, we'll check the function signature
        
        # Sample image data (in real scenario, this would be actual image bytes)
        sample_image_bytes = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
        
        result = await analyze_image_deepfake(sample_image_bytes, "image/png")
        
        assert "verdict" in result
        assert result["verdict"] in ["authentic", "suspicious", "ai_generated", "inconclusive"]
        assert "ai_generation_probability" in result
        print(f"✓ Deepfake analysis completed: {result['verdict']}")

    @pytest.mark.asyncio
    async def test_deepfake_has_required_fields(self):
        """Test: Verify deepfake analysis returns all required fields."""
        sample_image_bytes = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89'
        
        result = await analyze_image_deepfake(sample_image_bytes, "image/png")
        
        required_fields = [
            "verdict",
            "verdict_label",
            "gan_artifact_score",
            "face_manipulation_probability",
            "ai_generation_probability",
            "image_type",
            "key_evidence",
            "reasoning"
        ]
        
        for field in required_fields:
            assert field in result, f"Missing required field: {field}"
        
        # Verify scores are in valid range
        assert 0 <= result["gan_artifact_score"] <= 100
        assert 0 <= result["face_manipulation_probability"] <= 100
        assert 0 <= result["ai_generation_probability"] <= 100
        
        print(f"✓ All deepfake analysis fields present and valid")


class TestSourceBias:
    """Test cases for Source Bias / Source Comparison analysis mode."""

    @pytest.mark.asyncio
    async def test_compare_consistent_sources(self):
        """Test: Find contradictions between two coverage reports (CONSISTENT)."""
        text1 = """
        The World Health Organization announced today that COVID-19 vaccines are highly effective
        at preventing severe illness. According to their latest data, vaccinated individuals
        have 90% lower risk of hospitalization.
        """
        
        text2 = """
        WHO confirms that COVID-19 vaccines demonstrate 90% effectiveness in preventing
        severe cases requiring hospitalization according to recent epidemiological studies.
        """
        
        result = await compare_texts(text1, text2)
        
        assert result["verdict"] in ["consistent", "partially_consistent"]
        assert result["similarity_score"] >= 70
        assert len(result["agreements"]) > 0
        assert len(result["contradictions"]) == 0
        print(f"✓ Consistent sources verified: {result['verdict']}")

    @pytest.mark.asyncio
    async def test_compare_contradictory_sources(self):
        """Test: Compare contradictory articles."""
        reuters = """
        According to official government data, inflation rose 5% in March 2025.
        The central bank attributes this to increased oil prices and supply chain disruptions.
        """
        
        alternative = """
        Unofficial reports suggest inflation actually fell by 2% in March due to decreased consumer spending.
        Government figures are widely believed to be manipulated for political reasons.
        """
        
        result = await compare_texts(reuters, alternative)
        
        assert result["verdict"] in ["inconsistent", "partially_consistent"]
        assert len(result["contradictions"]) > 0
        print(f"✓ Contradictory sources identified: {len(result['contradictions'])} contradictions")

    @pytest.mark.asyncio
    async def test_compare_has_required_fields(self):
        """Test: Source comparison returns all required fields."""
        text1 = "The Earth is round"
        text2 = "The Earth is spherical"
        
        result = await compare_texts(text1, text2)
        
        required_fields = [
            "verdict",
            "verdict_label",
            "similarity_score",
            "text1_summary",
            "text2_summary",
            "agreements",
            "contradictions",
            "overall_analysis"
        ]
        
        for field in required_fields:
            assert field in result, f"Missing required field: {field}"
        
        assert result["verdict"] in ["consistent", "inconsistent", "partially_consistent"]
        assert 0 <= result["similarity_score"] <= 100
        
        print(f"✓ All source comparison fields present")


class TestIntegratedAnalysis:
    """Test cases combining multiple analysis modes."""

    @pytest.mark.asyncio
    async def test_fact_check_workflow(self):
        """Test: Complete fact-checking workflow."""
        # Step 1: Analyze if article is AI-written
        article = """
        Recent studies demonstrate that renewable energy sources have become increasingly viable
        for large-scale power generation. Furthermore, solar technology has witnessed significant
        improvements in efficiency metrics. It is therefore essential to consider transitioning
        to sustainable energy infrastructure.
        """
        
        ai_result = await detect_ai_text(article)
        assert "ai_probability" in ai_result
        
        # Step 2: Extract and verify claims
        claim = "Solar technology has witnessed significant improvements in efficiency"
        evidence = [
            {
                "title": "Solar Efficiency Trends",
                "url": "https://www.nature.com/articles/energy-research",
                "snippet": "Solar panel efficiency has increased from 15% to 22% over the past decade.",
                "credibility": 90
            }
        ]
        
        verify_result = await verify_claim(claim, evidence)
        assert verify_result["verdict"].lower() in ["true", "partially true"]
        
        print(f"✓ Complete workflow: AI detection + fact check passed")

    @pytest.mark.asyncio
    async def test_cross_source_verification(self):
        """Test: Verify claim across multiple sources."""
        claim = "The Euro is the official currency of France"
        evidence = [
            {
                "title": "Wikipedia: Euro",
                "url": "https://en.wikipedia.org/wiki/Euro",
                "snippet": "The euro is the official currency of 20 EU member states, including France.",
                "credibility": 90
            },
            {
                "title": "European Central Bank",
                "url": "https://www.ecb.europa.eu/euro/intro/html/index.en.html",
                "snippet": "The euro is used by France and 19 other member states of the European Union.",
                "credibility": 100
            }
        ]
        
        result = await verify_claim(claim, evidence)
        
        assert result["verdict"].lower() == "true"
        assert result["confidence"] >= 90
        print(f"✓ Cross-source verification: High confidence from multiple sources")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
