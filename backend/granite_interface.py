"""
IBM Granite LLM Interface with Mock Fallback
Handles interaction with IBM Granite model via Watsonx or provides intelligent mock responses
"""

import os
import json
from typing import Dict, List, Optional
from dotenv import load_dotenv

# Try to import Watsonx (optional dependency)
try:
    from ibm_watson_machine_learning.foundation_models import Model
    from ibm_watson_machine_learning.metanames import GenTextParamsMetaNames as GenParams
    WATSONX_AVAILABLE = True
except ImportError:
    WATSONX_AVAILABLE = False
    print("Watsonx not available, using mock responses")


class GraniteInterface:
    def __init__(self):
        """Initialize Granite interface with environment configuration"""
        load_dotenv()
        
        self.watsonx_available = WATSONX_AVAILABLE
        self.use_mock = not WATSONX_AVAILABLE
        
        # Check for Watsonx credentials
        self.api_key = os.getenv('WATSONX_API_KEY')
        self.project_id = os.getenv('WATSONX_PROJECT_ID')
        self.url = os.getenv('WATSONX_URL', 'https://us-south.ml.cloud.ibm.com')
        
        # Validate credentials if Watsonx is available
        if WATSONX_AVAILABLE and self.api_key and self.project_id:
            try:
                self.model = self._initialize_watsonx_model()
                self.use_mock = False
                print("Successfully connected to IBM Granite via Watsonx")
            except Exception as e:
                print(f"Watsonx initialization failed: {e}")
                print("Falling back to mock responses")
                self.use_mock = True
        else:
            if WATSONX_AVAILABLE:
                print("Watsonx credentials not found in .env file")
            print("Using mock response system")
    
    def _initialize_watsonx_model(self):
        """Initialize Watsonx model connection"""
        if not WATSONX_AVAILABLE:
            raise Exception("Watsonx library not available")
        
        # Granite model parameters
        model_id = "ibm/granite-13b-instruct"  # or appropriate Granite model ID
        
        parameters = {
            GenParams.DECODING_METHOD: "greedy",
            GenParams.MAX_NEW_TOKENS: 500,
            GenParams.MIN_NEW_TOKENS: 50,
            GenParams.TEMPERATURE: 0.7,
            GenParams.TOP_K: 50,
            GenParams.TOP_P: 0.9
        }
        
        model = Model(
            model_id=model_id,
            params=parameters,
            credentials={
                "apikey": self.api_key,
                "url": self.url
            },
            project_id=self.project_id
        )
        
        return model
    
    def generate_response(self, prompt: str, context: Optional[List[str]] = None) -> str:
        """
        Generate response using Granite model or mock system
        
        Args:
            prompt: Input prompt for the model
            context: Optional context documents to include
            
        Returns:
            Generated response text
        """
        if not self.use_mock:
            return self._call_watsonx(prompt, context)
        else:
            return self._generate_mock_response(prompt, context)
    
    def _call_watsonx(self, prompt: str, context: Optional[List[str]] = None) -> str:
        """Call actual Watsonx Granite model"""
        try:
            # Prepare full prompt with context
            full_prompt = prompt
            if context:
                context_text = "\n".join(context)
                full_prompt = f"Context information:\n{context_text}\n\nQuestion: {prompt}"
            
            # Generate response
            response = self.model.generate_text(prompt=full_prompt)
            return response.strip()
            
        except Exception as e:
            print(f"Watsonx API call failed: {e}")
            print("Falling back to mock response")
            return self._generate_mock_response(prompt, context)
    
    def _generate_mock_response(self, prompt: str, context: Optional[List[str]] = None) -> str:
        """
        Generate intelligent mock responses based on waste management knowledge
        This provides realistic, helpful responses without requiring API access
        """
        # Extract key terms from prompt for categorization
        prompt_lower = prompt.lower()
        
        # Response templates based on common waste management queries
        response_templates = {
            # Recycling guidance templates
            "recycling_bottle": [
                "Plastic bottles should be rinsed clean and placed in your recycling bin. Remove any caps or labels if possible. Most curbside recycling programs accept plastic bottles with recycling codes #1 and #2.",
                "For plastic bottle recycling, make sure to empty all contents and give it a quick rinse. Check your local recycling guidelines as some programs require bottles to be crushed or have caps removed.",
                "Place clean plastic bottles in your designated recycling container. Many recycling centers also accept bottle caps separately. Remember that black plastic bottles may not be recyclable in all areas."
            ],
            
            # Composting templates
            "composting_food": [
                "Food scraps like fruit peels and vegetable trimmings are perfect for composting. They provide nitrogen-rich 'green' material that helps create nutrient-rich soil amendment for your garden.",
                "Organic kitchen waste should go in your compost bin rather than the trash. Items like coffee grounds, egg shells, and fruit peels break down naturally and create valuable compost for plants.",
                "Your food scraps can be turned into garden gold through composting! Banana peels, apple cores, and vegetable peels make excellent compost material that enriches soil naturally."
            ],
            
            # Hazardous waste templates
            "hazardous_battery": [
                "Batteries contain toxic materials and should never go in regular trash. Take them to designated battery recycling centers, electronics stores, or municipal hazardous waste collection events.",
                "Used batteries require special handling due to heavy metals and chemicals. Many retailers offer battery recycling programs, or contact your local waste management authority for proper disposal locations.",
                "Battery disposal is regulated because of environmental hazards. Rechargeable, lithium, and alkaline batteries all have specific recycling requirements. Check with local retailers or waste facilities."
            ],
            
            # General environmental impact
            "environmental_impact": [
                "Proper recycling significantly reduces environmental impact by conserving natural resources, reducing energy consumption, and decreasing greenhouse gas emissions from manufacturing processes.",
                "When we recycle correctly, we're actively participating in environmental protection. Recycling one ton of paper saves 17 trees and 7,000 gallons of water while reducing air pollution by 74%.",
                "Effective waste sorting and recycling creates a positive environmental cascade effect - reduced landfill space, lower methane emissions, decreased raw material extraction, and cleaner air and water."
            ],
            
            # General guidance
            "general_guidance": [
                "For optimal waste management, follow the three R's: Reduce consumption, Reuse items when possible, and Recycle materials properly. When in doubt about specific items, contact your local waste management authority.",
                "The golden rule of recycling is: when in doubt, throw it out. Contaminated or questionable items can ruin entire batches of recyclables. Clean, dry, and properly sorted materials ensure successful recycling.",
                "Sustainable waste practices start with knowledge. Familiarize yourself with local recycling guidelines, invest in proper sorting containers, and educate family members about correct disposal methods."
            ]
        }
        
        # Match prompt to appropriate template category
        category = self._classify_prompt(prompt_lower)
        
        # Select appropriate template
        templates = response_templates.get(category, response_templates["general_guidance"])
        
        # Add context-aware enhancements
        enhanced_response = self._enhance_with_context(templates[0], context)
        
        return enhanced_response
    
    def _classify_prompt(self, prompt_lower: str) -> str:
        """Classify prompt type for appropriate response selection"""
        # Keyword-based classification
        if any(word in prompt_lower for word in ['bottle', 'plastic', 'container', 'package']):
            return "recycling_bottle"
        elif any(word in prompt_lower for word in ['food', 'peel', 'compost', 'organic', 'fruit', 'vegetable']):
            return "composting_food"
        elif any(word in prompt_lower for word in ['battery', 'electronic', 'phone', 'computer', 'hazardous']):
            return "hazardous_battery"
        elif any(word in prompt_lower for word in ['environment', 'impact', 'benefit', 'climate', 'pollution']):
            return "environmental_impact"
        else:
            return "general_guidance"
    
    def _enhance_with_context(self, base_response: str, context: Optional[List[str]]) -> str:
        """Enhance mock response with relevant context information"""
        if not context:
            return base_response
        
        # Extract key information from context
        context_text = " ".join(context).lower()
        
        # Add specific details based on context content
        enhancements = []
        
        if "energy" in context_text or "save" in context_text:
            enhancements.append(" This practice can save significant energy compared to producing new materials.")
        
        if "tree" in context_text or "forest" in context_text:
            enhancements.append(" It also helps preserve natural forests and biodiversity.")
        
        if "methane" in context_text or "landfill" in context_text:
            enhancements.append(" Proper sorting prevents harmful methane emissions from landfills.")
        
        if "local" in context_text or "community" in context_text:
            enhancements.append(" Your community likely has specific guidelines, so check local resources.")
        
        # Combine base response with enhancements
        enhanced_response = base_response
        if enhancements:
            enhanced_response += "".join(enhancements[:2])  # Limit enhancements for natural flow
        
        return enhanced_response
    
    def get_explanation(self, waste_item: str, category: str, is_recyclable: bool) -> str:
        """
        Generate detailed explanation for waste classification
        
        Args:
            waste_item: The item being classified
            category: Waste category
            is_recyclable: Whether item is recyclable
            
        Returns:
            Detailed explanation
        """
        prompt = f"Explain why {waste_item} is classified as {category} and whether it's recyclable. Provide environmental context."
        return self.generate_response(prompt)
    
    def get_tips(self, waste_item: str, category: str) -> List[str]:
        """
        Generate practical tips for handling specific waste items
        
        Args:
            waste_item: The item being classified
            category: Waste category
            
        Returns:
            List of practical tips
        """
        prompt = f"Provide 3-4 practical tips for properly disposing of or recycling {waste_item} in the {category} category."
        
        response = self.generate_response(prompt)
        
        # Convert response to list format
        tips = [tip.strip('- ').strip() for tip in response.split('\n') if tip.strip().startswith('-')]
        
        # Fallback if list format not detected
        if not tips:
            sentences = [s.strip() for s in response.split('.') if len(s.strip()) > 10]
            tips = sentences[:4] if sentences else [response[:100] + "..."]
        
        return tips


# Example usage
if __name__ == "__main__":
    granite = GraniteInterface()
    
    # Test different scenarios
    test_cases = [
        ("plastic water bottle", "recyclable"),
        ("banana peel", "organic"),
        ("lithium battery", "hazardous"),
        ("newspaper", "paper")
    ]
    
    for item, category in test_cases:
        print(f"\nItem: {item}")
        print(f"Category: {category}")
        print("-" * 40)
        
        explanation = granite.get_explanation(item, category, category != "hazardous")
        print(f"Explanation: {explanation}")
        
        tips = granite.get_tips(item, category)
        print(f"Tips: {tips}")