"""
LLM Explainer Service - Local LLM for Explainability (Ollama + Llama3)
"""

import asyncio
import json
from typing import Dict, Any, List, Optional
from datetime import datetime

try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    print("Warning: Ollama not available. Install with: pip install ollama")

from ..utils.logger import get_logger


class LLMExplainer:
    """
    LLM Explainer Service - Natural Language Explanations
    
    Features:
    - Local Llama3 inference via Ollama (no API keys)
    - Explains validation reasoning and results
    - Answers questions about confidence scores
    - Provides recommendations
    - Summarizes anomalies
    - 100% free and offline
    """
    
    def __init__(self, model_name: str = "llama3"):
        self.logger = get_logger("llm_explainer")
        self.model_name = model_name
        
        if OLLAMA_AVAILABLE:
            self._check_ollama_status()
        else:
            self.logger.warning("Ollama not available - using fallback explanations")
            self.ollama_available = False
    
    def _check_ollama_status(self):
        """Check if Ollama is running and model is available."""
        try:
            # Try to list models
            models = ollama.list()
            self.ollama_available = True
            
            # Check if our model is available
            model_available = any(
                model['name'].startswith(self.model_name)
                for model in models.get('models', [])
            )
            
            if not model_available:
                self.logger.warning(
                    f"Model '{self.model_name}' not found. "
                    f"Download with: ollama pull {self.model_name}"
                )
            else:
                self.logger.info(f"LLM Explainer initialized with {self.model_name}")
        except Exception as e:
            self.logger.warning(f"Ollama not accessible: {e}. Using fallback mode.")
            self.ollama_available = False
    
    async def explain_validation_result(self, provider_data: Dict[str, Any], 
                                       validation_results: Dict[str, Any]) -> str:
        """
        Explain validation results in natural language.
        
        Args:
            provider_data: Provider information
            validation_results: Validation results
            
        Returns:
            Natural language explanation
        """
        if not OLLAMA_AVAILABLE or not self.ollama_available:
            return self._fallback_explanation(provider_data, validation_results)
        
        try:
            # Prepare context
            context = self._prepare_validation_context(provider_data, validation_results)
            
            # Create prompt
            prompt = f"""You are a healthcare data quality expert. Explain the following provider validation results in clear, concise language.

Provider: {provider_data.get('name', 'Unknown')}
NPI: {provider_data.get('npi', 'N/A')}

Validation Results:
{json.dumps(validation_results, indent=2)}

Provide a brief explanation of:
1. Overall data quality
2. Key findings (positive or negative)
3. Any concerns or anomalies
4. Recommendations

Keep it under 150 words and use simple language."""
            
            # Get explanation from LLM
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={
                    "temperature": 0.3,  # More focused
                    "top_p": 0.9,
                    "max_tokens": 300
                }
            )
            
            explanation = response['response'].strip()
            self.logger.debug(f"Generated explanation ({len(explanation)} chars)")
            
            return explanation
        except Exception as e:
            self.logger.error(f"Error generating explanation: {e}")
            return self._fallback_explanation(provider_data, validation_results)
    
    async def explain_confidence_score(self, field: str, score: float, 
                                      details: Dict[str, Any]) -> str:
        """
        Explain why a specific field has a certain confidence score.
        
        Args:
            field: Field name
            score: Confidence score
            details: Additional details
            
        Returns:
            Explanation
        """
        if not OLLAMA_AVAILABLE or not self.ollama_available:
            return self._fallback_confidence_explanation(field, score, details)
        
        try:
            prompt = f"""Explain why the '{field}' field has a confidence score of {score:.2f} (out of 1.0).

Details:
{json.dumps(details, indent=2)}

Provide a brief, clear explanation in 2-3 sentences."""
            
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={"temperature": 0.3, "max_tokens": 150}
            )
            
            return response['response'].strip()
        except Exception as e:
            self.logger.error(f"Error explaining confidence: {e}")
            return self._fallback_confidence_explanation(field, score, details)
    
    async def answer_question(self, question: str, context: Dict[str, Any]) -> str:
        """
        Answer a question about validation results.
        
        Args:
            question: User question
            context: Relevant context data
            
        Returns:
            Answer
        """
        if not OLLAMA_AVAILABLE or not self.ollama_available:
            return self._fallback_answer(question)
        
        try:
            prompt = f"""You are a healthcare data validation expert assistant. Answer the following question based on the provided context.

Context:
{json.dumps(context, indent=2)}

Question: {question}

Provide a clear, concise answer in 2-3 sentences."""
            
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={"temperature": 0.4, "max_tokens": 200}
            )
            
            return response['response'].strip()
        except Exception as e:
            self.logger.error(f"Error answering question: {e}")
            return self._fallback_answer(question)
    
    async def summarize_anomalies(self, anomalies: List[Dict[str, Any]]) -> str:
        """
        Summarize detected anomalies.
        
        Args:
            anomalies: List of anomaly data
            
        Returns:
            Summary
        """
        if not anomalies:
            return "No anomalies detected. All validation checks passed successfully."
        
        if not OLLAMA_AVAILABLE or not self.ollama_available:
            return self._fallback_anomaly_summary(anomalies)
        
        try:
            prompt = f"""Summarize the following data validation anomalies in clear, actionable language:

{json.dumps(anomalies, indent=2)}

Provide:
1. A brief overview of the issues
2. Severity assessment
3. Recommended next steps

Keep it under 100 words."""
            
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={"temperature": 0.3, "max_tokens": 200}
            )
            
            return response['response'].strip()
        except Exception as e:
            self.logger.error(f"Error summarizing anomalies: {e}")
            return self._fallback_anomaly_summary(anomalies)
    
    async def generate_recommendations(self, provider_data: Dict[str, Any], 
                                      qa_results: Dict[str, Any]) -> List[str]:
        """
        Generate actionable recommendations.
        
        Args:
            provider_data: Provider information
            qa_results: QA analysis results
            
        Returns:
            List of recommendations
        """
        if not OLLAMA_AVAILABLE or not self.ollama_available:
            return self._fallback_recommendations(qa_results)
        
        try:
            prompt = f"""Based on the following provider data quality analysis, provide 3-5 specific, actionable recommendations to improve data quality:

Provider: {provider_data.get('name', 'Unknown')}
Overall Confidence: {qa_results.get('overall_confidence', 0):.2f}

Issues:
{json.dumps(qa_results.get('anomalies', []), indent=2)}

Provide recommendations as a numbered list."""
            
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={"temperature": 0.5, "max_tokens": 300}
            )
            
            # Parse recommendations from response
            text = response['response'].strip()
            recommendations = [
                line.strip() for line in text.split('\n')
                if line.strip() and (line.strip()[0].isdigit() or line.startswith('-'))
            ]
            
            return recommendations[:5]  # Top 5
        except Exception as e:
            self.logger.error(f"Error generating recommendations: {e}")
            return self._fallback_recommendations(qa_results)
    
    def _prepare_validation_context(self, provider_data: Dict[str, Any], 
                                   validation_results: Dict[str, Any]) -> str:
        """Prepare context for LLM prompt."""
        return f"""
Provider Information:
- Name: {provider_data.get('name', 'Unknown')}
- NPI: {provider_data.get('npi', 'N/A')}
- Specialty: {provider_data.get('specialty', 'N/A')}
- Location: {provider_data.get('address', 'N/A')}

Validation Summary:
- Overall Confidence: {validation_results.get('overall_confidence', 0):.2f}
- Fields Validated: {len(validation_results.get('field_scores', {}))}
- Anomalies Detected: {len(validation_results.get('anomalies', []))}
"""
    
    def _fallback_explanation(self, provider_data: Dict[str, Any], 
                            validation_results: Dict[str, Any]) -> str:
        """Fallback explanation without LLM."""
        confidence = validation_results.get('overall_confidence', 0.0)
        anomalies = validation_results.get('anomalies', [])
        
        if confidence >= 0.8:
            quality = "excellent"
            assessment = "The provider data is highly reliable and complete."
        elif confidence >= 0.6:
            quality = "good"
            assessment = "The provider data is generally reliable with minor issues."
        elif confidence >= 0.4:
            quality = "fair"
            assessment = "The provider data has some quality concerns that should be addressed."
        else:
            quality = "poor"
            assessment = "The provider data requires significant improvement and verification."
        
        explanation = f"**Data Quality: {quality.upper()}**\n\n"
        explanation += f"{assessment} "
        explanation += f"Overall confidence score is {confidence:.1%}.\n\n"
        
        if anomalies:
            explanation += f"**Concerns:** {len(anomalies)} anomalies detected. "
            high_severity = sum(1 for a in anomalies if a.get('severity') == 'high')
            if high_severity:
                explanation += f"{high_severity} require immediate attention. "
        
        explanation += "\n\n**Recommendation:** "
        if confidence < 0.7:
            explanation += "Manual review recommended to verify and update provider information."
        else:
            explanation += "Data quality is acceptable for most use cases."
        
        return explanation
    
    def _fallback_confidence_explanation(self, field: str, score: float, 
                                       details: Dict[str, Any]) -> str:
        """Fallback confidence explanation."""
        sources = details.get('sources', [])
        
        explanation = f"The '{field}' field has a confidence score of {score:.1%}. "
        
        if score >= 0.8:
            explanation += "This indicates high confidence based on "
        elif score >= 0.6:
            explanation += "This indicates moderate confidence based on "
        else:
            explanation += "This indicates low confidence based on "
        
        if sources:
            explanation += f"{len(sources)} validation source(s). "
        else:
            explanation += "limited validation data. "
        
        if score < 0.7:
            explanation += "Consider additional verification."
        
        return explanation
    
    def _fallback_answer(self, question: str) -> str:
        """Fallback answer."""
        return (
            "I'm currently in fallback mode. To get detailed answers, "
            "please install Ollama and download the Llama3 model: "
            "`ollama pull llama3`"
        )
    
    def _fallback_anomaly_summary(self, anomalies: List[Dict[str, Any]]) -> str:
        """Fallback anomaly summary."""
        if not anomalies:
            return "No anomalies detected."
        
        high = sum(1 for a in anomalies if a.get('severity') == 'high')
        medium = sum(1 for a in anomalies if a.get('severity') == 'medium')
        low = len(anomalies) - high - medium
        
        summary = f"**{len(anomalies)} Anomalies Detected:**\n\n"
        
        if high:
            summary += f"- {high} high severity issue(s) requiring immediate attention\n"
        if medium:
            summary += f"- {medium} medium severity issue(s) to address\n"
        if low:
            summary += f"- {low} low severity issue(s) for review\n"
        
        summary += "\n**Recommendation:** Review and resolve high-severity issues first."
        
        return summary
    
    def _fallback_recommendations(self, qa_results: Dict[str, Any]) -> List[str]:
        """Fallback recommendations."""
        recommendations = []
        
        confidence = qa_results.get('overall_confidence', 0.0)
        anomalies = qa_results.get('anomalies', [])
        
        if confidence < 0.7:
            recommendations.append(
                "Overall confidence is low - perform manual verification of provider data"
            )
        
        high_severity = [a for a in anomalies if a.get('severity') == 'high']
        if high_severity:
            recommendations.append(
                f"Address {len(high_severity)} high-severity anomalies immediately"
            )
        
        field_scores = qa_results.get('field_scores', {})
        low_fields = [f for f, data in field_scores.items() if data.get('confidence_score', 1) < 0.5]
        if low_fields:
            recommendations.append(
                f"Validate fields with low confidence: {', '.join(low_fields[:3])}"
            )
        
        if not recommendations:
            recommendations.append("Data quality is good - continue regular monitoring")
        
        return recommendations
    
    def get_status(self) -> Dict[str, Any]:
        """Get explainer status."""
        return {
            "ollama_available": OLLAMA_AVAILABLE and self.ollama_available,
            "model": self.model_name,
            "mode": "llm" if (OLLAMA_AVAILABLE and self.ollama_available) else "fallback"
        }


# Singleton instance
_llm_explainer_instance: Optional[LLMExplainer] = None


def get_llm_explainer(model_name: str = "llama3") -> LLMExplainer:
    """Get or create LLM explainer singleton."""
    global _llm_explainer_instance
    if _llm_explainer_instance is None:
        _llm_explainer_instance = LLMExplainer(model_name)
    return _llm_explainer_instance


