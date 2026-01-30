"""
Agentic AI Reasoning System for Waste Classification
Intelligent agent that understands, classifies, and provides advice on waste management
"""

from typing import Dict, List, Optional, Tuple
import re
from enum import Enum

from rag import WasteRAG
from granite_interface import GraniteInterface
from scoring import ScoringSystem, ActionCategory


class WasteType(Enum):
    """Enumeration of waste types"""
    ORGANIC = "organic"
    PLASTIC = "plastic"
    PAPER = "paper"
    METAL = "metal"
    GLASS = "glass"
    ELECTRONIC = "electronic"
    HAZARDOUS = "hazardous"
    TEXTILE = "textile"
    OTHER = "other"


class BinType(Enum):
    """Enumeration of bin types"""
    WET = "Wet/Organic"
    DRY = "Dry/Recyclable"
    RECYCLABLE = "Recyclable"
    HAZARDOUS = "Hazardous"
    LANDFILL = "Landfill"


class WasteAgent:
    def __init__(self):
        """Initialize the waste management agent"""
        self.rag = WasteRAG("../data")
        self.granite = GraniteInterface()
        self.scorer = ScoringSystem()
        
        # Waste classification patterns
        self.classification_patterns = self._build_classification_patterns()
        
        print("Waste Management Agent initialized successfully")
    
    def _build_classification_patterns(self) -> Dict[WasteType, List[str]]:
        """Build regex patterns for waste classification"""
        return {
            WasteType.ORGANIC: [
                r'\b(food|fruit|vegetable|peel|scraps|compost|organic|biodegradable|kitchen)\b',
                r'\b(coffee|tea|egg|nut|shell|bread|pasta|rice)\b',
                r'\b(garden|yard|grass|leaf|plant|flower)\b'
            ],
            WasteType.PLASTIC: [
                r'\b(plastic|bottle|container|bag|package|packaging)\b',
                r'\b(polyethylen|polypropylene|pet|hdpe|ldpe|pp|ps)\b'
            ],
            WasteType.PAPER: [
                r'\b(paper|cardboard|newspaper|magazine|office|envelope)\b',
                r'\b(box|catalog|junk mail|book|notebook)\b'
            ],
            WasteType.METAL: [
                r'\b(metal|aluminum|steel|tin|can|foil)\b',
                r'\b(copper|iron|bronze|brass)\b'
            ],
            WasteType.GLASS: [
                r'\b(glass|bottle|jar|window)\b'
            ],
            WasteType.ELECTRONIC: [
                r'\b(electronic|battery|phone|computer|laptop|tablet)\b',
                r'\b(tv|monitor|printer|charger|keyboard|mouse)\b'
            ],
            WasteType.HAZARDOUS: [
                r'\b(hazardous|chemical|paint|pesticide|solvent|oil)\b',
                r'\b(medical|needle|syringe|thermometer|medication)\b',
                r'\b(motor oil|antifreeze|drain cleaner|propane)\b'
            ],
            WasteType.TEXTILE: [
                r'\b(clothing|textile|fabric|shirt|pants|dress|jeans)\b',
                r'\b(shoe|sock|hat|jacket|coat)\b'
            ]
        }
    
    def analyze_waste(self, 
                     waste_description: str, 
                     location: str = "urban",
                     user_id: str = "default") -> Dict:
        """
        Main analysis method - analyzes waste and provides comprehensive guidance
        
        Args:
            waste_description: Text description of the waste item
            location: Location context (urban/suburban/rural)
            user_id: User identifier for scoring
            
        Returns:
            Comprehensive analysis results
        """
        print(f"Analyzing waste: '{waste_description}' from {location}")
        
        # Step 1: Classify the waste type
        waste_type = self._classify_waste_type(waste_description)
        print(f"Classified as: {waste_type.value}")
        
        # Step 2: Determine recyclability
        is_recyclable, reasons = self._determine_recyclability(waste_description, waste_type)
        print(f"Recyclable: {is_recyclable}")
        
        # Step 3: Determine appropriate bin
        bin_type = self._determine_bin_type(waste_type, is_recyclable)
        print(f"Bin type: {bin_type.value}")
        
        # Step 4: Retrieve relevant information using RAG
        relevant_info = self._retrieve_relevant_info(waste_description, waste_type)
        
        # Step 5: Generate explanation using Granite/LLM
        explanation = self._generate_explanation(waste_description, waste_type, is_recyclable, relevant_info)
        
        # Step 6: Generate practical tips
        tips = self._generate_tips(waste_description, waste_type, bin_type)
        
        # Step 7: Calculate reward points
        points_info = self.scorer.calculate_points(
            waste_item=waste_description,
            category=waste_type.value,
            is_recyclable=is_recyclable,
            action_taken=f"analyzed {waste_description}",
            user_id=user_id
        )
        
        # Step 8: Get environmental impact information
        environmental_impact = self._get_environmental_impact(waste_type, is_recyclable)
        
        # Compile final result
        result = {
            'waste_item': waste_description,
            'category': waste_type.value.title(),
            'recyclable': is_recyclable,
            'bin_type': bin_type.value,
            'explanation': explanation,
            'tips': tips,
            'environmental_impact': environmental_impact,
            'points': points_info,
            'nearby_centers': self._get_nearby_centers(waste_type, location),
            'confidence': self._calculate_confidence(waste_description, waste_type),
            'timestamp': self._get_timestamp()
        }
        
        return result
    
    def _classify_waste_type(self, description: str) -> WasteType:
        """Classify waste type using pattern matching and RAG"""
        description_lower = description.lower()
        
        # Check patterns first
        for waste_type, patterns in self.classification_patterns.items():
            for pattern in patterns:
                if re.search(pattern, description_lower):
                    return waste_type
        
        # If no pattern match, use RAG to help classify
        rag_results = self.rag.retrieve_relevant_info(description, top_k=1)
        if rag_results:
            content = rag_results[0]['content'].lower()
            # Look for category indicators in RAG results
            if any(word in content for word in ['organic', 'compost', 'food']):
                return WasteType.ORGANIC
            elif any(word in content for word in ['plastic', 'bottle']):
                return WasteType.PLASTIC
            elif any(word in content for word in ['paper', 'cardboard']):
                return WasteType.PAPER
            elif any(word in content for word in ['metal', 'aluminum']):
                return WasteType.METAL
            elif any(word in content for word in ['glass', 'bottle']):
                return WasteType.GLASS
            elif any(word in content for word in ['electronic', 'battery']):
                return WasteType.ELECTRONIC
            elif any(word in content for word in ['hazardous', 'chemical']):
                return WasteType.HAZARDOUS
        
        return WasteType.OTHER
    
    def _determine_recyclability(self, description: str, waste_type: WasteType) -> Tuple[bool, List[str]]:
        """Determine if item is recyclable with reasoning"""
        reasons = []
        description_lower = description.lower()
        
        # Known non-recyclable items
        non_recyclable_indicators = [
            'styrofoam', 'foam', 'ceramic', 'dish', 'pyrex',
            'diaper', 'sanitary', 'cigarette', 'pet waste',
            'greasy', 'oily', 'contaminated'
        ]
        
        if any(indicator in description_lower for indicator in non_recyclable_indicators):
            reasons.append("Item contains materials that are not currently recyclable")
            return False, reasons
        
        # Organic waste is technically recyclable (compostable)
        if waste_type == WasteType.ORGANIC:
            reasons.append("Organic waste should be composted rather than recycled")
            return False, reasons  # Not traditional recycling
        
        # Hazardous items require special handling
        if waste_type == WasteType.HAZARDOUS:
            reasons.append("Requires special handling due to toxic materials")
            return False, reasons
        
        # Most other categories are recyclable with proper preparation
        if waste_type in [WasteType.PLASTIC, WasteType.PAPER, WasteType.METAL, WasteType.GLASS]:
            reasons.append("Standard recyclable material with proper preparation")
            return True, reasons
        
        # Default case
        reasons.append("Check with local recycling guidelines for specific item")
        return False, reasons
    
    def _determine_bin_type(self, waste_type: WasteType, is_recyclable: bool) -> BinType:
        """Determine appropriate bin type"""
        if waste_type == WasteType.ORGANIC:
            return BinType.WET
        elif waste_type == WasteType.HAZARDOUS:
            return BinType.HAZARDOUS
        elif is_recyclable:
            return BinType.RECYCLABLE
        else:
            return BinType.LANDFILL
    
    def _retrieve_relevant_info(self, description: str, waste_type: WasteType) -> List[str]:
        """Retrieve relevant information using RAG"""
        # Get general information about the waste type
        type_info = self.rag.get_category_specific_info(waste_type.value, "rules")
        
        # Get specific information about the item
        item_info = self.rag.retrieve_relevant_info(description, top_k=2)
        
        # Combine and format information
        relevant_context = []
        for info in type_info + item_info:
            relevant_context.append(info['content'])
        
        return relevant_context[:3]  # Limit to top 3 most relevant pieces
    
    def _generate_explanation(self, description: str, waste_type: WasteType, 
                            is_recyclable: bool, context: List[str]) -> str:
        """Generate detailed explanation using Granite/LLM"""
        prompt = f"""Explain why "{description}" is classified as {waste_type.value} 
        and whether it should be recycled. Be concise but informative."""
        
        return self.granite.generate_response(prompt, context)
    
    def _generate_tips(self, description: str, waste_type: WasteType, bin_type: BinType) -> List[str]:
        """Generate practical disposal tips"""
        return self.granite.get_tips(description, waste_type.value)
    
    def _get_environmental_impact(self, waste_type: WasteType, is_recyclable: bool) -> str:
        """Get environmental impact information"""
        if is_recyclable:
            impact_text = f"Properly recycling {waste_type.value} waste helps conserve natural resources, "
            impact_text += "reduces energy consumption, and decreases greenhouse gas emissions."
        else:
            impact_text = f"Improper disposal of {waste_type.value} waste can lead to environmental "
            impact_text += "contamination and increased landfill burden."
        
        return impact_text
    
    def _get_nearby_centers(self, waste_type: WasteType, location: str) -> List[Dict]:
        """Get nearby recycling center information (placeholder)"""
        # This would integrate with mapping APIs in a real implementation
        center_types = {
            WasteType.ELECTRONIC: ["Electronics Recycling Center", "E-Waste Facility"],
            WasteType.HAZARDOUS: ["Hazardous Waste Collection Site", "Chemical Disposal Facility"],
            WasteType.TEXTILE: ["Textile Recycling Center", "Clothing Donation Center"]
        }
        
        centers = []
        relevant_types = center_types.get(waste_type, ["Local Recycling Center"])
        
        for center_type in relevant_types:
            centers.append({
                'name': f"{center_type} (Generic)",
                'distance': "Check local directory",
                'hours': "Varies by location",
                'accepted_materials': waste_type.value
            })
        
        return centers
    
    def _calculate_confidence(self, description: str, waste_type: WasteType) -> float:
        """Calculate confidence level in classification"""
        # Simple confidence calculation based on pattern matching strength
        description_lower = description.lower()
        
        # Count matching patterns
        pattern_matches = 0
        for pattern in self.classification_patterns[waste_type]:
            if re.search(pattern, description_lower):
                pattern_matches += 1
        
        # Base confidence
        confidence = 0.7 + (pattern_matches * 0.1)
        return min(confidence, 0.95)  # Cap at 95%
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()


# Example usage
if __name__ == "__main__":
    agent = WasteAgent()
    
    # Test various waste items
    test_items = [
        "plastic water bottle",
        "banana peel", 
        "lithium battery",
        "newspaper",
        "broken glass"
    ]
    
    for item in test_items:
        print(f"\n{'='*50}")
        print(f"Analyzing: {item}")
        print('='*50)
        
        result = agent.analyze_waste(item, "urban", "test_user")
        
        print(f"Category: {result['category']}")
        print(f"Recyclable: {result['recyclable']}")
        print(f"Bin Type: {result['bin_type']}")
        print(f"Points Earned: {result['points']['points_earned']}")
        print(f"Explanation: {result['explanation']}")
        print(f"Tips: {result['tips']}")