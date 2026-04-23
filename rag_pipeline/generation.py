"""
LLM-based generation and reasoning
"""
from typing import List, Optional
from langchain.chat_models import ChatOpenAI
from langchain.schema import SystemMessage, HumanMessage
from utils.logger import rag_logger
from utils.performance import measure_latency, StageTimer
from utils.cache import cache_manager
from config import Config


class LLMGenerator:
    """Generate responses using LLM"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model_name=Config.LLM_MODEL,
            temperature=Config.TEMPERATURE,
            max_tokens=Config.MAX_TOKENS,
            openai_api_key=Config.OPENAI_API_KEY
        )
    
    @measure_latency("llm_generation")
    def generate(self, prompt: str, context: str = None) -> str:
        """
        Generate response from LLM
        
        Args:
            prompt: Main prompt
            context: Additional context
            
        Returns:
            Generated text
        """
        # Check cache
        cache_key = cache_manager.cache._generate_key("llm:generate", prompt, context)
        cached = cache_manager.get(cache_key)
        if cached:
            rag_logger.info("LLM generation retrieved from cache")
            return cached
        
        try:
            with StageTimer("llm_generation_execution"):
                messages = [
                    SystemMessage(content="You are a pharmaceutical expert analyst."),
                ]
                
                if context:
                    messages.append(HumanMessage(content=f"Context:\n{context}\n\nQuestion:\n{prompt}"))
                else:
                    messages.append(HumanMessage(content=prompt))
                
                response = self.llm(messages)
                result = response.content
            
            cache_manager.set(cache_key, result)
            
            rag_logger.info(
                f"LLM generation completed",
                extra={"tokens": len(result.split())}
            )
            return result
        except Exception as e:
            rag_logger.error(f"LLM generation failed: {e}")
            # Fallback response
            return f"Unable to generate response: {str(e)}"
    
    @measure_latency("llm_reasoning")
    def reason(self, query: str, context: List[str]) -> dict:
        """
        Perform reasoning over context
        
        Args:
            query: Query to reason about
            context: List of context documents
            
        Returns:
            Reasoning result with explanation
        """
        context_text = "\n---\n".join(context)
        
        prompt = f"""Analyze the following pharmaceutical market context and provide reasoning.

CONTEXT:
{context_text}

QUERY:
{query}

Provide your analysis with specific reasoning."""
        
        result = self.generate(prompt, context_text)
        
        return {
            "query": query,
            "context_docs": len(context),
            "reasoning": result
        }
    
    @measure_latency("llm_extraction")
    def extract_structured(self, text: str, schema: dict) -> dict:
        """
        Extract structured information from text
        
        Args:
            text: Text to extract from
            schema: Schema for extraction (keys to extract)
            
        Returns:
            Extracted structured data
        """
        keys = ", ".join(schema.keys())
        prompt = f"""Extract the following information from the text:
{keys}

TEXT:
{text}

Provide extracted values as JSON format."""
        
        result = self.generate(prompt)
        return {"extracted": result, "schema": schema}


class ResponseComposer:
    """Compose final responses"""
    
    @staticmethod
    def compose_analysis(reasoning: str, scores: dict, 
                        recommendations: List[str] = None) -> dict:
        """
        Compose complete analysis response
        
        Args:
            reasoning: LLM reasoning output
            scores: Dictionary of scores
            recommendations: List of recommendations
            
        Returns:
            Composed response
        """
        return {
            "reasoning": reasoning,
            "scores": scores,
            "recommendations": recommendations or [],
            "formatted": f"""
ANALYSIS REPORT
===============

REASONING:
{reasoning}

SCORES:
{chr(10).join(f'  - {k}: {v}' for k, v in scores.items())}

RECOMMENDATIONS:
{chr(10).join(f'  - {r}' for r in (recommendations or []))}
"""
        }


# Global instance
_llm_generator = None


def get_llm_generator() -> LLMGenerator:
    """Get or create global LLM generator"""
    global _llm_generator
    if _llm_generator is None:
        _llm_generator = LLMGenerator()
    return _llm_generator
