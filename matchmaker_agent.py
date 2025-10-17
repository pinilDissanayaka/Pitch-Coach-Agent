import json
from openai import OpenAI
from typing import List, Optional
import logging
from models import (
    EntrepreneurProfile,
    InvestorProfile,
    InvestorMatch,
    MatchResponse,
    BusinessCategory
)

logger = logging.getLogger(__name__)


class MatchmakerAgent:
    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key)

    def find_matches(
        self,
        entrepreneur: EntrepreneurProfile,
        investors: List[InvestorProfile]
    ) -> MatchResponse:
        """
        Find and rank matching investors for an entrepreneur.

        Args:
            entrepreneur: EntrepreneurProfile
            investors: List of available InvestorProfile

        Returns:
            MatchResponse with ranked matches
        """
        try:
            if not investors:
                # Generate sample investors for demo
                investors = self._get_sample_investors()

            # Calculate matches
            matches = []
            for investor in investors:
                match_score, matching_factors = self._calculate_match_score(
                    entrepreneur, investor
                )

                if match_score > 0:  # Only include relevant matches
                    # Generate AI-powered reason
                    reason = self._generate_match_reason(
                        entrepreneur, investor, matching_factors
                    )

                    matches.append(InvestorMatch(
                        investor_id=investor.investor_id,
                        investor_name=investor.name,
                        match_score=match_score,
                        reason=reason,
                        matching_factors=matching_factors
                    ))

            # Sort by match score (highest first)
            matches.sort(key=lambda x: x.match_score, reverse=True)

            # Take top 5 matches
            top_matches = matches[:5]

            return MatchResponse(
                entrepreneur_id=entrepreneur.user_id,
                matches=top_matches,
                success=True,
                message=f"Found {len(top_matches)} matching investors"
            )

        except Exception as e:
            logger.error(f"Error finding matches: {str(e)}")
            return MatchResponse(
                entrepreneur_id=entrepreneur.user_id,
                matches=[],
                success=False,
                message=f"Error: {str(e)}"
            )

    def _calculate_match_score(
        self,
        entrepreneur: EntrepreneurProfile,
        investor: InvestorProfile
    ) -> tuple[float, List[str]]:
        """
        Calculate match score between entrepreneur and investor.

        Returns:
            Tuple of (score, matching_factors)
        """
        score = 0.0
        matching_factors = []

        # Factor 1: Business category match (30 points)
        if entrepreneur.business_category in investor.categories:
            score += 30
            matching_factors.append(f"Category match: {entrepreneur.business_category.value}")

        # Factor 2: District/location match (25 points)
        if entrepreneur.district in investor.districts:
            score += 25
            matching_factors.append(f"Location match: {entrepreneur.district}")

        # Factor 3: Investment amount range (25 points)
        if investor.min_investment <= entrepreneur.requested_amount <= investor.max_investment:
            score += 25
            matching_factors.append(
                f"Amount fits budget: {entrepreneur.requested_amount:,.0f} LKR"
            )

        # Factor 4: Completeness score (20 points)
        completeness_bonus = (entrepreneur.completeness_score / 100) * 20
        score += completeness_bonus
        if entrepreneur.has_image and entrepreneur.has_audio:
            matching_factors.append("Complete profile with image and audio")

        return score, matching_factors

    def _generate_match_reason(
        self,
        entrepreneur: EntrepreneurProfile,
        investor: InvestorProfile,
        matching_factors: List[str]
    ) -> str:
        """
        Use OpenAI to generate a personalized match reason.

        Args:
            entrepreneur: EntrepreneurProfile
            investor: InvestorProfile
            matching_factors: List of matching factors

        Returns:
            Personalized reason string
        """
        try:
            prompt = f"""
You are an investment matchmaking assistant. Create a compelling, concise reason (1-2 sentences) why this investor should consider this entrepreneur's pitch.

Entrepreneur Details:
- Business: {entrepreneur.business_category.value}
- Location: {entrepreneur.district}
- Pitch: {entrepreneur.pitch_text[:200]}
- Requested Amount: {entrepreneur.requested_amount:,.0f} LKR

Investor Details:
- Name: {investor.name}
- Interests: {', '.join([cat.value for cat in investor.categories])}
- Preferred Districts: {', '.join(investor.districts)}

Matching Factors: {', '.join(matching_factors)}

Create a persuasive reason that highlights the strongest match factors. Make it personal and specific.
"""

            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a matchmaking assistant. Generate concise, compelling match reasons in 1-2 sentences."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=150
            )

            reason = response.choices[0].message.content.strip()
            return reason

        except Exception as e:
            logger.error(f"Error generating match reason: {str(e)}")
            # Fallback reason
            return f"This pitch matches your interest in {entrepreneur.business_category.value} startups in {entrepreneur.district} district."

    def _get_sample_investors(self) -> List[InvestorProfile]:
        """
        Generate sample investors for demonstration.

        Returns:
            List of sample InvestorProfile objects
        """
        return [
            InvestorProfile(
                investor_id="inv001",
                name="Colombo Ventures",
                districts=["Colombo", "Gampaha", "Kalutara"],
                categories=[BusinessCategory.TECHNOLOGY, BusinessCategory.SERVICES],
                min_investment=100000,
                max_investment=5000000
            ),
            InvestorProfile(
                investor_id="inv002",
                name="Southern Growth Fund",
                districts=["Hambantota", "Galle", "Matara"],
                categories=[BusinessCategory.AGRICULTURE, BusinessCategory.FOOD],
                min_investment=200000,
                max_investment=3000000
            ),
            InvestorProfile(
                investor_id="inv003",
                name="Green Earth Investments",
                districts=["Anuradhapura", "Polonnaruwa", "Kurunegala"],
                categories=[BusinessCategory.AGRICULTURE, BusinessCategory.MANUFACTURING],
                min_investment=300000,
                max_investment=2000000
            ),
            InvestorProfile(
                investor_id="inv004",
                name="Artisan Capital",
                districts=["Kandy", "Nuwara Eliya", "Badulla"],
                categories=[BusinessCategory.CRAFTS, BusinessCategory.RETAIL],
                min_investment=100000,
                max_investment=1500000
            ),
            InvestorProfile(
                investor_id="inv005",
                name="Universal Ventures",
                districts=["Colombo", "Hambantota", "Jaffna", "Trincomalee"],
                categories=[
                    BusinessCategory.TECHNOLOGY,
                    BusinessCategory.FOOD,
                    BusinessCategory.SERVICES,
                    BusinessCategory.RETAIL
                ],
                min_investment=500000,
                max_investment=10000000
            ),
            InvestorProfile(
                investor_id="inv006",
                name="Rural Development Partners",
                districts=["Hambantota", "Moneragala", "Ampara"],
                categories=[BusinessCategory.AGRICULTURE, BusinessCategory.OTHER],
                min_investment=50000,
                max_investment=800000
            )
        ]
