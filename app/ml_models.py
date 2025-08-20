import numpy as np
import pandas as pd
from typing import List, Dict, Tuple, Optional
import streamlit as st
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
from sentence_transformers import SentenceTransformer
import re
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')
try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')

from config.settings import Config


class MLModels:
    """Advanced ML models for question generation and analysis"""
    
    def __init__(self):
        self.config = Config()
        self.embedding_model = None
        self.tfidf_vectorizer = None
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize ML models"""
        try:
            # Initialize sentence transformer
            self.embedding_model = SentenceTransformer(self.config.EMBEDDING_MODEL)
            
            # Initialize TF-IDF vectorizer
            self.tfidf_vectorizer = TfidfVectorizer(
                max_features=1000,
                stop_words='english',
                ngram_range=(1, 2)
            )
            
        except Exception as e:
            pass
    
    def generate_embeddings(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings for a list of texts"""
        if not self.embedding_model:
            return np.array([])
        
        try:
            embeddings = self.embedding_model.encode(texts)
            return embeddings
        except Exception as e:
            st.error(f"Error generating embeddings: {e}")
            return np.array([])
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate semantic similarity between two texts"""
        if not self.embedding_model:
            return 0.0
        
        try:
            embeddings = self.embedding_model.encode([text1, text2])
            similarity = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
            return float(similarity)
        except Exception as e:
            st.error(f"Error calculating similarity: {e}")
            return 0.0
    
    def extract_key_phrases(self, text: str, top_k: int = 10) -> List[str]:
        """Extract key phrases from text using TF-IDF"""
        if not self.tfidf_vectorizer:
            return []
        
        try:
            # Fit and transform the text
            tfidf_matrix = self.tfidf_vectorizer.fit_transform([text])
            feature_names = self.tfidf_vectorizer.get_feature_names_out()
            
            # Get top features
            scores = tfidf_matrix.toarray()[0]
            top_indices = np.argsort(scores)[-top_k:]
            
            key_phrases = [feature_names[i] for i in top_indices if scores[i] > 0]
            return key_phrases
            
        except Exception as e:
            st.error(f"Error extracting key phrases: {e}")
            return []
    
    def score_question_quality(self, question: Dict, source_text: str) -> Dict:
        """Score the quality of a generated question"""
        scores = {}
        
        try:
            question_text = question.get('question', '')
            answer_text = question.get('answer', '')
            
            # 1. Relevance Score (semantic similarity to source)
            relevance_score = self.calculate_similarity(question_text, source_text)
            scores['relevance'] = relevance_score
            
            # 2. Clarity Score (based on question structure)
            clarity_score = self._calculate_clarity_score(question_text)
            scores['clarity'] = clarity_score
            
            # 3. Difficulty Score (based on question complexity)
            difficulty_score = self._calculate_difficulty_score(question_text)
            scores['difficulty'] = difficulty_score
            
            # 4. Completeness Score (has answer, proper format)
            completeness_score = self._calculate_completeness_score(question)
            scores['completeness'] = completeness_score
            
            # 5. Overall Quality Score (weighted average)
            overall_score = (
                relevance_score * 0.3 +
                clarity_score * 0.25 +
                difficulty_score * 0.25 +
                completeness_score * 0.2
            )
            scores['overall'] = overall_score
            
            return scores
            
        except Exception as e:
            st.error(f"Error scoring question quality: {e}")
            return {'overall': 0.0}
    
    def _calculate_clarity_score(self, question_text: str) -> float:
        """Calculate clarity score based on question structure"""
        try:
            # Remove punctuation and convert to lowercase
            clean_text = re.sub(r'[^\w\s]', '', question_text.lower())
            words = clean_text.split()
            
            if len(words) < 5:
                return 0.3  # Too short
            elif len(words) > 50:
                return 0.4  # Too long
            
            # Check for question words
            question_words = ['what', 'when', 'where', 'who', 'why', 'how', 'which']
            has_question_word = any(word in question_words for word in words)
            
            # Check for proper sentence structure
            has_verb = any(word in ['is', 'are', 'was', 'were', 'do', 'does', 'did'] for word in words)
            
            score = 0.5  # Base score
            
            if has_question_word:
                score += 0.3
            if has_verb:
                score += 0.2
            
            return min(score, 1.0)
            
        except Exception:
            return 0.5
    
    def _calculate_difficulty_score(self, question_text: str) -> float:
        """Calculate difficulty score based on question complexity"""
        try:
            # Simple difficulty estimation
            question_lower = question_text.lower()
            
            # Easy indicators
            easy_indicators = ['what', 'when', 'where', 'who', 'is', 'are', 'was', 'were']
            easy_count = sum(1 for word in easy_indicators if word in question_lower)
            
            # Hard indicators
            hard_indicators = ['why', 'how', 'explain', 'analyze', 'compare', 'evaluate', 'discuss']
            hard_count = sum(1 for word in hard_indicators if word in question_lower)
            
            # Length factor
            word_count = len(question_text.split())
            length_factor = min(word_count / 20, 1.0)
            
            # Calculate score
            if hard_count > easy_count:
                score = 0.7 + (length_factor * 0.3)
            elif easy_count > hard_count:
                score = 0.3 + (length_factor * 0.2)
            else:
                score = 0.5 + (length_factor * 0.2)
            
            return min(score, 1.0)
            
        except Exception:
            return 0.5
    
    def _calculate_completeness_score(self, question: Dict) -> float:
        """Calculate completeness score based on question structure"""
        try:
            score = 0.0
            
            # Check if question text exists
            if question.get('question'):
                score += 0.4
            
            # Check if answer exists
            if question.get('answer'):
                score += 0.3
            
            # Check if question type is specified
            if question.get('type'):
                score += 0.2
            
            # Check if options exist for multiple choice
            if question.get('type') == 'Multiple Choice' and question.get('options'):
                if len(question['options']) >= 4:
                    score += 0.1
            
            return score
            
        except Exception:
            return 0.5
    
    def rank_questions(self, questions: List[Dict], source_text: str, top_k: int = None) -> List[Dict]:
        """Rank questions by quality and relevance"""
        if not questions:
            return []
        
        try:
            # Score each question
            scored_questions = []
            for question in questions:
                scores = self.score_question_quality(question, source_text)
                question['quality_scores'] = scores
                scored_questions.append(question)
            
            # Sort by overall quality score
            ranked_questions = sorted(
                scored_questions,
                key=lambda x: x['quality_scores'].get('overall', 0),
                reverse=True
            )
            
            # Return top k questions
            if top_k:
                ranked_questions = ranked_questions[:top_k]
            
            return ranked_questions
            
        except Exception as e:
            st.error(f"Error ranking questions: {e}")
            return questions
    
    def find_similar_questions(self, target_question: str, questions: List[Dict], threshold: float = 0.7) -> List[Dict]:
        """Find questions similar to the target question"""
        try:
            similar_questions = []
            
            for question in questions:
                question_text = question.get('question', '')
                similarity = self.calculate_similarity(target_question, question_text)
                
                if similarity >= threshold:
                    question['similarity_score'] = similarity
                    similar_questions.append(question)
            
            # Sort by similarity score
            similar_questions.sort(key=lambda x: x['similarity_score'], reverse=True)
            
            return similar_questions
            
        except Exception as e:
            st.error(f"Error finding similar questions: {e}")
            return []
    
    def generate_question_analytics(self, questions: List[Dict], source_text: str) -> Dict:
        """Generate comprehensive analytics for questions"""
        try:
            analytics = {
                'total_questions': len(questions),
                'question_types': {},
                'difficulty_distribution': {},
                'quality_scores': {
                    'average_overall': 0.0,
                    'average_relevance': 0.0,
                    'average_clarity': 0.0,
                    'average_difficulty': 0.0,
                    'average_completeness': 0.0
                },
                'key_phrases': [],
                'recommendations': []
            }
            
            if not questions:
                return analytics
            
            # Analyze question types
            for question in questions:
                q_type = question.get('type', 'Unknown')
                analytics['question_types'][q_type] = analytics['question_types'].get(q_type, 0) + 1
            
            # Analyze difficulty distribution
            for question in questions:
                difficulty = question.get('difficulty', 'Medium')
                analytics['difficulty_distribution'][difficulty] = analytics['difficulty_distribution'].get(difficulty, 0) + 1
            
            # Calculate average quality scores
            total_scores = {'overall': 0, 'relevance': 0, 'clarity': 0, 'difficulty': 0, 'completeness': 0}
            scored_count = 0
            
            for question in questions:
                if 'quality_scores' in question:
                    scores = question['quality_scores']
                    for key in total_scores:
                        total_scores[key] += scores.get(key, 0)
                    scored_count += 1
            
            if scored_count > 0:
                for key in total_scores:
                    analytics['quality_scores'][f'average_{key}'] = total_scores[key] / scored_count
            
            # Extract key phrases from source text
            analytics['key_phrases'] = self.extract_key_phrases(source_text, top_k=10)
            
            # Generate recommendations
            analytics['recommendations'] = self._generate_recommendations(analytics)
            
            return analytics
            
        except Exception as e:
            st.error(f"Error generating analytics: {e}")
            return {}
    
    def _generate_recommendations(self, analytics: Dict) -> List[str]:
        """Generate recommendations based on analytics"""
        recommendations = []
        
        try:
            # Quality recommendations
            avg_overall = analytics['quality_scores']['average_overall']
            if avg_overall < 0.6:
                recommendations.append("Consider regenerating questions for better quality")
            
            # Type distribution recommendations
            type_counts = analytics['question_types']
            if len(type_counts) < 2:
                recommendations.append("Try generating more diverse question types")
            
            # Difficulty recommendations
            difficulty_counts = analytics['difficulty_distribution']
            if 'Easy' in difficulty_counts and difficulty_counts['Easy'] > len(difficulty_counts) * 0.7:
                recommendations.append("Consider generating more challenging questions")
            
            return recommendations
            
        except Exception:
            return ["Unable to generate recommendations"]


# Convenience function for Streamlit
def get_ml_models():
    """Get an instance of ML models"""
    return MLModels() 