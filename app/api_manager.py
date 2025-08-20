import os
import time
from typing import List, Dict, Optional
import streamlit as st

import google.generativeai as genai
from groq import Groq
from config.settings import Config


class DualAPIManager:
    """Manages Gemini and Groq APIs with fallback functionality"""
    
    def __init__(self):
        self.config = Config()
        self.gemini_client = None
        self.groq_client = None
        self._initialize_clients()
    
    def _initialize_clients(self):
        """Initialize API clients"""
        # Initialize Gemini
        if self.config.GEMINI_API_KEY:
            try:
                genai.configure(api_key=self.config.GEMINI_API_KEY)
                self.gemini_client = genai.GenerativeModel(self.config.GEMINI_MODEL)
            except Exception as e:
                pass
        
        # Initialize Groq
        if self.config.GROQ_API_KEY and self.config.GROQ_API_KEY != "your_groq_api_key_here":
            try:
                self.groq_client = Groq(api_key=self.config.GROQ_API_KEY)
            except Exception as e:
                pass
    
    def generate_questions_gemini(self, text: str, num_questions: int = 5, question_types: List[str] = None) -> List[Dict]:
        """Generate questions using Gemini API"""
        if not self.gemini_client:
            return []
        
        if question_types is None:
            question_types = ["Multiple Choice", "True/False", "Short Answer"]
        
        try:
            prompt = self._create_question_prompt(text, num_questions, question_types)
            
            response = self.gemini_client.generate_content(prompt)
            
            if response.text:
                return self._parse_gemini_response(response.text, question_types)
            else:
                return []
                
        except Exception as e:
            return []
    
    def generate_questions_groq(self, text: str, num_questions: int = 5, question_types: List[str] = None) -> List[Dict]:
        """Generate questions using Groq API"""
        if not self.groq_client:
            return []
        
        if question_types is None:
            question_types = ["Multiple Choice", "True/False", "Short Answer"]
        
        try:
            prompt = self._create_question_prompt(text, num_questions, question_types)
            
            response = self.groq_client.chat.completions.create(
                model=self.config.GROQ_MODEL,
                messages=[
                    {"role": "system", "content": "You are an expert question generator for educational content."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.7
            )
            
            if response.choices and response.choices[0].message.content:
                return self._parse_groq_response(response.choices[0].message.content, question_types)
            else:
                return []
                
        except Exception as e:
            return []
    
    def _create_question_prompt(self, text: str, num_questions: int, question_types: List[str]) -> str:
        """Create a prompt for question generation"""
        
        # Truncate text if too long
        max_chars = 4000
        if len(text) > max_chars:
            text = text[:max_chars] + "..."
        
        prompt = f"""
Based on the following text, generate {num_questions} questions covering the specified types: {', '.join(question_types)}.

Text:
{text}

Instructions:
1. Generate questions that test understanding of key concepts
2. Make questions clear and unambiguous
3. For multiple choice questions, provide 4 options (A, B, C, D)
4. For true/false questions, make them factual
5. For short answer questions, ask for specific details

Format your response as:
QUESTION 1: [Question text]
TYPE: [Question type]
OPTIONS: [For multiple choice: A) option1, B) option2, C) option3, D) option4]
ANSWER: [Correct answer]

QUESTION 2: [Question text]
TYPE: [Question type]
ANSWER: [Correct answer]

... and so on.
"""
        return prompt
    
    def _parse_gemini_response(self, response_text: str, question_types: List[str]) -> List[Dict]:
        """Parse Gemini API response into structured format"""
        questions = []
        
        # Simple parsing - split by "QUESTION"
        parts = response_text.split("QUESTION")
        
        for part in parts[1:]:  # Skip first empty part
            try:
                lines = part.strip().split('\n')
                question_text = ""
                question_type = ""
                options = []
                answer = ""
                
                for line in lines:
                    line = line.strip()
                    if line.startswith("TYPE:"):
                        question_type = line.replace("TYPE:", "").strip()
                    elif line.startswith("OPTIONS:"):
                        options_text = line.replace("OPTIONS:", "").strip()
                        options = [opt.strip() for opt in options_text.split(',')]
                    elif line.startswith("ANSWER:"):
                        answer = line.replace("ANSWER:", "").strip()
                    elif line and not line.startswith(("TYPE:", "OPTIONS:", "ANSWER:")):
                        question_text += line + " "
                
                if question_text.strip():
                    questions.append({
                        'question': question_text.strip(),
                        'type': question_type,
                        'options': options,
                        'answer': answer,
                        'source': 'Gemini'
                    })
                    
            except Exception as e:
                st.warning(f"Error parsing question: {e}")
                continue
        
        return questions
    
    def _parse_groq_response(self, response_text: str, question_types: List[str]) -> List[Dict]:
        """Parse Groq API response into structured format"""
        # Use same parsing logic as Gemini
        return self._parse_gemini_response(response_text, question_types)
    
    def fallback_generate(self, text: str, num_questions: int = 5, question_types: List[str] = None) -> List[Dict]:
        """Generate questions with fallback between APIs"""
        
        if question_types is None:
            question_types = ["Multiple Choice", "True/False", "Short Answer"]
        
        # Try Groq first (since Gemini has quota issues)
        if self.groq_client:
            questions = self.generate_questions_groq(text, num_questions, question_types)
            if questions:
                return questions
        
        # Fallback to Gemini
        if self.gemini_client:
            questions = self.generate_questions_gemini(text, num_questions, question_types)
            if questions:
                return questions
        
        # If both APIs fail, return empty list
        return []
    
    def health_check(self) -> Dict[str, bool]:
        """Check the health of both APIs"""
        health_status = {
            'gemini': False,
            'groq': False
        }
        
        # Test Gemini
        if self.gemini_client:
            try:
                # Simple test call
                response = self.gemini_client.generate_content("Hello")
                health_status['gemini'] = True
            except:
                health_status['gemini'] = False
        
        # Test Groq
        if self.groq_client:
            try:
                # Simple test call
                response = self.groq_client.chat.completions.create(
                    model=self.config.GROQ_MODEL,
                    messages=[{"role": "user", "content": "Hello"}],
                    max_tokens=10
                )
                health_status['groq'] = True
            except:
                health_status['groq'] = False
        
        return health_status


# Convenience function for Streamlit
def get_api_manager():
    """Get an instance of the API manager"""
    return DualAPIManager() 